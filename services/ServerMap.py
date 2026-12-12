import json
from typing import Optional, Any, Dict, List
from factory.dto.ChannelDto import ChannelDto
from factory.dto.GuildDto import GuildDto
from factory.dto.MemberDto import MemberDto
from factory.dto.MessageDto import MessageDto
from factory.dto.ServerMapDto import ServerMapDto
from factory.ServerMapFactory import ServerMapFactory
from services.QueueMessageProcessor import QueueMessageProcessor
from services.Mongo import Mongo
from core.Config import Config
from core.Logger import Logger
from utils.guild_wrapper import GuildWrapper
from utils.member_wrapper import MemberWrapper
from utils.message_wrapper import MessageWrapper
from utils.channel_wrapper import ChannelWrapper
from core.EnvParser import is_json


class ServerMap:
    """
    Orchestrates building a ServerMap payload (create/update/delete),
    queuing it, and—when consumed—loading it into a typed DTO.
    """

    def __init__(
        self,
        message_wrapper: Optional[MessageWrapper] = None,
        message_wrapper_before: Optional[MessageWrapper] = None,
        message_wrapper_after: Optional[MessageWrapper] = None,
        channel_wrapper: Optional[ChannelWrapper] = None,
        member_wrapper: Optional[MemberWrapper] = None,
        guild_wrapper: Optional[GuildWrapper] = None,
        event: Optional[str] = "create",
        use_for_queue: bool = False,
        include_message: bool = True,
    ):
        # include_message=False leaves the message itself out of the payload
        # (used when the bot has no MESSAGE_CONTENT intent: the text would be
        # empty). Server, channel and member data are still mapped.
        self.include_message: bool = include_message
        env = Config().env()
        self.mongo_db_name = env.get("MONGO_DISCORD_DB", "str", "MONGO_DISCORD_DB")
        self.mongo_msg_col = env.get(
            "MONGO_DISCORD_MESSAGES_COLLECTION",
            "str",
            "MONGO_DISCORD_MESSAGES_COLLECTION",
        )
        self.mongo_user_col = env.get(
            "MONGO_DISCORD_USERS_COLLECTION", "str", "MONGO_DISCORD_USERS_COLLECTION"
        )
        self.mongo_srv_col = env.get(
            "MONGO_DISCORD_SERVERS_COLLECTION",
            "str",
            "MONGO_DISCORD_SERVERS_COLLECTION",
        )
        self.mongo_chan_col = env.get(
            "MONGO_DISCORD_CHANNELS_COLLECTION",
            "str",
            "MONGO_DISCORD_CHANNELS_COLLECTION",
        )
        self.redis_queue = env.get(
            "REDIS_SERVER_MAP_QUEUE", "str", "REDIS_SERVER_MAP_QUEUE"
        )

        self.logger = Logger("ServerMap").get_logger()
        self.queue_processor = QueueMessageProcessor(self.logger)

        if not use_for_queue:
            if event in ("create", "delete"):
                if message_wrapper is None:
                    raise ValueError(f"event={event} requires a message_wrapper")
            elif event == "update":
                if not (message_wrapper_before and message_wrapper_after):
                    raise ValueError("update requires before and after wrappers")
            else:
                raise ValueError(f"unknown event: {event}")

            self.event = event  # "create" | "update" | "delete"
            self.message_wrapper = message_wrapper
            self.message_wrapper_before = message_wrapper_before
            self.message_wrapper_after = message_wrapper_after
            self.channel_wrapper = channel_wrapper
            self.member_wrapper = member_wrapper
            self.guild_wrapper = guild_wrapper

            self._raw_payload: Dict[str, Any] = self._build_payload()

    def _build_payload(self) -> Dict[str, Any]:
        # common parts
        user_data = ServerMapFactory.create_user_dto(self.member_wrapper)
        channel_data = ServerMapFactory.create_channel_dto(self.channel_wrapper)
        server_data = (
            ServerMapFactory.create_server_dto(self.guild_wrapper)
            if self.guild_wrapper and self.guild_wrapper.get_guild_id() != 0
            else None
        )

        if self.event in ("create", "delete"):
            if self.message_wrapper is None:
                raise ValueError(f"event={self.event!r} requires a message_wrapper")
            message_data = (
                ServerMapFactory.create_message_dto(
                    self.message_wrapper, event=self.event
                )
                if self.include_message
                else None
            )
            return {
                "event": self.event,
                "message": message_data,
                "user": user_data,
                "channel": channel_data,
                "server": server_data,
            }

        if self.event == "update":
            if not (self.message_wrapper_before and self.message_wrapper_after):
                raise ValueError("event='update' requires both before & after wrappers")

            if self.include_message:
                edit_payload = ServerMapFactory.create_edit_message_dto(
                    before=self.message_wrapper_before,
                    after=self.message_wrapper_after,
                )
            else:
                edit_payload = {"event": "update", "old_message": None, "new_message": None}
            return {
                **edit_payload,
                "user": user_data,
                "channel": channel_data,
                "server": server_data,
            }

        raise ValueError(f"Unsupported event type: {self.event!r}")

    def send_to_queue(self) -> None:
        """
        Serialize and push the assembled payload onto Redis.
        """
        try:
            serialized = json.dumps(self._raw_payload, default=str)
            result = self.queue_processor.send_to_queue(
                queue_name_env_key="REDIS_SERVER_MAP_QUEUE",
                item=serialized,
            )
            if not result.get("status", False):
                err = result.get("error", "<unknown>")
                self.logger.error(
                    f"Failed to enqueue payload={self._raw_payload} "
                    f"into queue='{self.redis_queue}': {err}"
                )
        except Exception as e:
            self.logger.error(
                f"Error sending payload to queue='{self.redis_queue}': {e}",
                exc_info=True,
            )

    def __load_payload(self, raw: Dict[str, Any]) -> ServerMapDto:
        """
        Wrap a raw dict into a ServerMapDto for typed access.
        """
        return ServerMapDto(raw)

    def __handle_data(self, message: str) -> any:
        return json.loads(message) if is_json(message) else None

    def process_queue(self) -> None:
        """
        Pop all messages from Redis, convert to DTOs, and store.
        """
        try:
            messages: List[Dict[str, Any]] = self.queue_processor.process_queue(
                queue_name_env_key="REDIS_SERVER_MAP_QUEUE",
                process_function=self.__handle_data,
                is_unique=False,
            )

            if not messages:
                self.logger.info("No messages to process.")
                return

            for raw in messages:
                dto = ServerMapDto(raw)
                # 1) upsert server
                if dto.server:
                    self.store_or_update_server(dto.server)

                # 2) upsert channel
                if dto.channel:
                    self.store_or_update_channel(dto.channel)

                # 3) upsert member
                if dto.user:
                    self.store_or_update_member(dto.user)

                # 4) store message(s)
                self.store_message(dto)

        except Exception as e:
            self.logger.error(f"Unable to process queue payload: {e}", exc_info=True)

    def store_or_update_member(self, member: MemberDto) -> None:
        """
        Upsert member by discord_user_id.
        """
        instance = Mongo()
        db = instance.get_client()
        exists = (
            db.from_db(self.mongo_db_name)
            .from_table(self.mongo_user_col)
            .where("discord_user_id", "=", str(member.id), False)
            .where("full_username", "=", member.full_username)
            .count()
        )

        if exists.is_ok() and exists.get_count() == 0:
            member_data = member.to_dict()
            member_data["discord_user_id"] = str(member_data["discord_user_id"])
            member_data["guild_id"] = str(member_data["guild_id"])

            res = (
                db.into_db(self.mongo_db_name)
                .into_table(self.mongo_user_col)
                .insert(member_data)
            )
            if res.is_ok():
                self.logger.info(f"Stored Member: {member.id} ({member.username})")
            else:
                self.logger.warning(
                    f"Failed to store Member {member.id}: {res.get_error()}"
                )
        else:
            # will add an update method here at a later time
            pass

    def store_or_update_channel(self, channel: ChannelDto) -> None:
        """
        Upsert channel by discord_channel_id.
        """
        instance = Mongo()
        db = instance.get_client()
        exists = (
            db.from_db(self.mongo_db_name)
            .from_table(self.mongo_chan_col)
            .where("discord_channel_id", "=", str(channel.channel_id), False)
            .where("name", "=", channel.name)
            .count()
        )

        if exists.is_ok() and exists.get_count() == 0:
            channel_data = channel.to_dict()
            channel_data["discord_channel_id"] = str(channel_data["discord_channel_id"])
            channel_data["guild_id"] = str(channel_data["guild_id"])
            channel_data["category_id"] = str(channel_data["category_id"])

            res = (
                db.into_db(self.mongo_db_name)
                .into_table(self.mongo_chan_col)
                .insert(channel_data)
            )

            if res.is_ok():
                self.logger.info(
                    f"Stored Channel: {channel.channel_id} ({channel.name})"
                )
            else:
                self.logger.warning(
                    f"Failed to store Channel {channel.channel_id}: {res.get_error()}"
                )

        else:
            pass  # update method is not implemented yet

    def store_or_update_server(self, server: GuildDto) -> None:
        """
        Upsert server by discord_server_id.
        """

        instance = Mongo()
        db = instance.get_client()
        exists = (
            db.from_db(self.mongo_db_name)
            .from_table(self.mongo_srv_col)
            .where("discord_server_id", "=", str(server.discord_server_id), False)
            .where("name", "=", server.name)
            .first()
        )

        if exists.is_ok() and exists.get_count() == 0:
            server_data = server.to_dict()
            server_data["discord_server_id"] = str(server_data["discord_server_id"])
            server_data["owner_id"] = str(server_data["owner_id"])

            res = (
                db.into_db(self.mongo_db_name)
                .into_table(self.mongo_srv_col)
                .insert(server_data)
            )
            if res.is_ok():
                self.logger.info(
                    f"Stored Server: {server.discord_server_id} ({server.name})"
                )
            else:
                self.logger.warning(
                    f"Failed to store Server {server.discord_server_id}: {res.get_error()}"
                )
        else:
            pass  # or upsert(...)

    def store_message(self, dto: ServerMapDto) -> None:
        if dto.message is None and dto.old_message is None and dto.new_message is None:
            # Message left out at the source (no MESSAGE_CONTENT intent).
            return

        instance = Mongo()
        db = instance.get_client()

        def _insert(msg: MessageDto) -> None:
            msg_data = msg.to_dict()
            for fld in ("discord_message_id", "channel_id", "author_id", "guild_id"):
                msg_data[fld] = str(msg_data[fld])

            content = msg_data.get("content", "")
            if not isinstance(content, str) or content.strip() == "":
                self.logger.info("Skipped message as it was empty.")
                return

            res = (
                db.into_db(self.mongo_db_name)
                .into_table(self.mongo_msg_col)
                .insert(msg_data)
            )
            tag = {"update_before": "Old", "update_after": "New"}.get(msg.event, "Msg")
            if res.is_ok():
                self.logger.info(f"Stored {tag} Message: {msg.message_id}")
            else:
                self.logger.warning(
                    f"Failed to store {tag} Message {msg.message_id}: {res.get_error()}"
                )

        if dto.event in ("create", "delete"):
            if dto.message:
                _insert(dto.message)
            else:
                self.logger.error(f"No message to store for event={dto.event}")

        elif dto.event == "update":
            old, new = dto.old_message, dto.new_message
            if old and new:
                old_data, new_data = old.to_dict(), new.to_dict()
                if old_data != new_data:
                    _insert(new)
                else:
                    self.logger.info(
                        f"No changes detected for message {new.message_id}; skipping."
                    )
            else:
                self.logger.error("Missing old or new message in DTO for update")

        else:
            self.logger.error(f"Unsupported message event: {dto.event}")
