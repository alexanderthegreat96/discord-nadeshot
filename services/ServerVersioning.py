from datetime import datetime
from core.Logger import Logger
from models.DiscordServer import DiscordServer
from models.JoinedServer import JoinedServer
from models.ServerSubscription import ServerSubscription
from models.WhitelistedServer import WhitelistedServer
from utils.guild_wrapper import GuildWrapper
from core.Config import Config
from services.PublishLog import PublishLog
from utils.member_wrapper import MemberWrapper
from discord import Member
from core.Cache import Cache
import json
from dateutil.relativedelta import relativedelta
from utils.user_info import UserInfo


class ServerVersioning:
    def __init__(self, guild: GuildWrapper, logger: Logger):
        self.server: GuildWrapper = guild
        self.logger: Logger = logger

        self.config: Config = Config()
        self.publish_log = PublishLog()
        self.cache = Cache()
        self.members_queue_name: str = self.config.env().get(
            "REDIS_MEMBER_SYNC_QUEUE", "str", "sync-members"
        )

        cache_key: str = self.config.env().get(
            "DISCORD_SERVER_DATA_CACHE_KEY", "str", "discord-server"
        )
        self.server_cache_key: str = f"{cache_key}:{self.server.get_guild_id()}"

    def batch_queue_members(self):
        members = self.server.get_guild_members()
        if not members:
            warning_message: str = f"Unable to sync members from: {self.server.get_guild_name()}. Member list seems to be empty."
            self.logger.warning(warning_message)
            self.publish_log.publish_to_queue(warning_message)

        for member in members:
            if not isinstance(member, Member):
                self.logger.warning(
                    "Unable to loop over members. 'member' is not an instance of discord.Member"
                )
                return

            wrapper = MemberWrapper(member)
            user_info = {
                "discord_user_id": wrapper.get_id(),
                "discord_user_name": wrapper.get_username(),
                "global_name": wrapper.get_global_name(),
                "is_bot": int(wrapper.is_bot()),
                "age_in_days": wrapper.get_age_in_days(),
                "signup_date": wrapper.get_created_at(),
            }

            throw_in_queue = self.cache.enqueue_item_unique(
                self.members_queue_name, json.dumps(user_info), str(wrapper.get_id())
            )

            if not throw_in_queue["status"]:
                warning_message: str = (
                    "Unable to send member to queue: "
                    + self.members_queue_name
                    + ". Error: "
                    + throw_in_queue["error"]
                )
                self.logger.warning(warning_message)
                # self.publish_log.publish_to_queue(warning_message)
                return

    def join_server(self):
        if self.server.get_guild_id != 0:
            # will skip DMs
            if not JoinedServer.where(
                "discord_server_id", "=", self.server.get_guild_id()
            ).first():
                try:
                    JoinedServer.create(
                        {
                            "discord_server_id": self.server.get_guild_id(),
                            "bot-variant": self.config.env().get(
                                "BOT_VARIANT", "string", "isac-v2-master"
                            ),
                            "join_date": datetime.now().strftime("%Y-%m-%d"),
                        }
                    )
                    self.logger.success(
                        f"Created a new server entry for: {self.server.get_guild_name()} in joined_servers."
                    )
                except Exception as e:
                    warning_message: str = f"There was an issue attempting to insert a new server in joined_servers: {e}"
                    self.logger.warning(warning_message)
                    self.publish_log.publish_to_queue(warning_message)

    def set_subscription(self) -> None:
        if self.server.get_guild_id() != 0:
            if not ServerSubscription.where(
                "discord_server_id", "=", self.server.get_guild_id()
            ).first():
                sub_data: dict = {
                    "discord_server_id": self.server.get_guild_id(),
                    "discord_owner_id": self.server.get_owner_id(),
                    "expires_at": (datetime.now() + relativedelta(hours=48)).strftime(
                        "%Y-%m-%d"
                    ),
                    "plan_type": "trial",
                    "is_premium": 0,
                    "is_permanent": 0,
                }

                # staff members that own servers
                # have their subscription set to unlimited

                user_info = UserInfo(self.server.get_owner_id())
                if user_info and user_info.is_staff():
                    sub_data["expires_at"] = (
                        (datetime.now() + relativedelta(years=100)).strftime(
                            "%Y-%m-%d"
                        ),
                    )
                    sub_data["plan_type"] = "unlimited"
                    sub_data["is_premium"] = 1
                    sub_data["is_permanent"] = 1

                try:
                    ServerSubscription.create(sub_data)

                    self.logger.success(
                        f"Created a new server subscription entry for: {self.server.get_guild_name()} in server_subscriptions."
                    )

                except Exception as e:
                    warning_message: str = f"There was an issue attempting to insert a new server entry in server_subscriptions: {e}"
                    self.logger.warning(warning_message)
                    self.publish_log.publish_to_queue(warning_message)
            else:
                self.logger.info(
                    f"Skipping creating a new server subscription for {self.server.get_guild_name()} as it already exists."
                )

    # used to whitelisted server for staff members
    def whitelist_staff_server(self) -> None:
        if self.server.get_guild_id() != 0:
            user_info = UserInfo(self.server.get_owner_id())
            if user_info and user_info.is_staff():
                if not WhitelistedServer.where(
                    "discord_server_id", "=", self.server.get_guild_id()
                ).first():
                    try:
                        WhitelistedServer.create(
                            {"discord_server_id": self.server.get_guild_id()}
                        )
                        message: str = f"Server: {self.server.get_guild_name()} has been whitelisted."
                        self.logger.success(message)
                        self.publish_log.publish_to_queue(message)
                    except Exception as e:
                        message: str = f"Unable to create whitelisted entry for server: {self.server.get_guild_name()}. Error: {e}"
                        self.logger.error(message)
                        self.publish_log.publish_to_queue(message)
                else:
                    self.logger.info(
                        f"Skipped whitelisting server: {self.server.get_guild_name()} as it already is whitelisted."
                    )

    def has_cached_data(self) -> bool:
        cached_data: dict = self.cache.get_data(self.server_cache_key)
        return cached_data["status"]

    def save_cache_entry(self, server_data: dict) -> None:
        if self.has_cached_data():
            return

        # cache for 6 hours
        save_cache: dict = self.cache.set_data(
            self.server_cache_key, json.dumps(server_data), 21600
        )
        if not save_cache["status"]:
            self.logger.error(f"Unable to store cache data: {save_cache.get('error')}")

    def main(self) -> None:
        if self.server.get_guild_id() != 0:
            # prevent unnecessary database queries
            if self.has_cached_data():
                return

            # should skip DMs
            if (
                not DiscordServer.where(
                    "discord_server_id", "=", self.server.get_guild_id()
                )
                .where("discord_server_name", "=", self.server.get_guild_name())
                .first()
            ):
                try:
                    # Insert a new record into the database
                    server_data: dict = {
                        "discord_server_id": self.server.get_guild_id(),
                        "discord_server_name": self.server.get_guild_name(),
                        "discord_owner_id": self.server.get_owner_id(),
                        "member_count": self.server.get_member_count(),
                        "age_in_days": self.server.get_age_in_days(),
                        "creation_date": self.server.get_creation_date(),
                    }

                    DiscordServer.create(server_data)
                    self.save_cache_entry(server_data)

                    self.logger.success(
                        f"Created a new server entry for: {self.server.get_guild_name()}"
                    )
                except Exception as e:
                    warning_message: str = f"There was an issue attempting to insert a new server in discord_servers: {e}"
                    self.logger.warning(warning_message)
                    self.publish_log.publish_to_queue(warning_message)
            else:
                try:
                    DiscordServer.where(
                        "discord_server_id", "=", self.server.get_guild_id()
                    ).where(
                        "discord_server_name", "=", self.server.get_guild_name()
                    ).update(
                        {
                            "discord_owner_id": self.server.get_owner_id(),
                            "member_count": self.server.get_member_count(),
                            "age_in_days": self.server.get_age_in_days(),
                            "creation_date": self.server.get_creation_date(),
                        }
                    )

                    self.save_cache_entry(
                        {
                            "discord_server_id": self.server.get_guild_id(),
                            "discord_server_name": self.server.get_guild_name(),
                            "discord_owner_id": self.server.get_owner_id(),
                            "member_count": self.server.get_member_count(),
                            "age_in_days": self.server.get_age_in_days(),
                            "creation_date": self.server.get_creation_date(),
                        }
                    )

                    self.logger.success(
                        f"Updated a new server entry for: {self.server.get_guild_name()}"
                    )
                except Exception as e:
                    warning_message: str = f"There was an issue attempting to update an existing server in discord_servers: {e}"
                    self.logger.warning(warning_message)
                    self.publish_log.publish_to_queue(warning_message)
