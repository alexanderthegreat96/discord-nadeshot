import json
from typing import List, Dict, Any

from discord.ext import commands

from core.Logger import Logger
from services.QueueMessageProcessor import QueueMessageProcessor
from core.Cache import Cache
from core.Config import Config
from core.EnvParser import is_json
from factory.EmbedFactory import EmbedFactory
from models.SentCheater import SentCheater
from models.ServerNotification import ServerNotification
from services.PublishMessage import PublishMessage


class LatestCheaterNotification:
    def __init__(self, bot: commands.Bot, logger: Logger):
        self.bot: commands.Bot = bot
        self.logger: Logger = logger

        config = Config()
        self.cache: Cache = Cache(
            config.env().get("ISAC_API_REDIS_KEY", "str", "isac-v2-api")
        )
        self.processor: QueueMessageProcessor = QueueMessageProcessor(self.logger)
        self.publish_message: PublishMessage = PublishMessage()

        self.notification_type: str = "latest-cheater"

        # Map platform to readable text once, so we don’t have to hardcode repeatedly.
        self.platform_mapping: Dict[str, str] = {
            "pc": "PC / Ubisoft Connect",
            "uplay": "PC / Ubisoft Connect",
            "xbox": "XBOX Live",
            "xbl": "XBOX Live",
            "playstation": "Playstation Network",
            "psn": "Playstation Network",
        }

    def grab_identifier(self, message: str) -> str:
        """
        Simple pass-through. Could be more complex if needed.
        """
        return message

    async def main(self):
        """
        The main task to process new cheater identifiers, build an embed, and publish
        to Discord channels.
        """
        self.logger.info("Task: LatestCheaterNotification has started...")

        # 1. Get unique identifiers from the queue
        identifiers: List[str] = self.processor.process_queue(
            queue_name_env_key="REDIS_LATEST_CHEATER_QUEUE",
            process_function=self.grab_identifier,
            is_unique=True,
        )

        if not identifiers:
            self.logger.info("No identifiers to process for the latest cheater queue.")
            return

        # 2. Process each identifier
        for identifier in identifiers:
            # 2a. Skip if already published
            if SentCheater.where("identifier", "=", identifier).first():
                self.logger.info(f"Skipping {identifier} as it was already published.")
                continue  # use 'continue' instead of 'return' so we process all identifiers

            # 2b. Retrieve cached data
            cached_data: dict = self.cache.get_data(f"accounts:{identifier}")
            if not cached_data.get("status"):
                self.logger.info(
                    f"Skipped: {identifier} as it had no cache equivalent."
                )
                continue

            player_data_raw = cached_data.get("data")

            if isinstance(player_data_raw, bytes):
                player_data_raw = player_data_raw.decode("utf-8", errors="replace")

            if not is_json(player_data_raw):
                self.logger.info(
                    f"Skipped: {identifier} because its cached data is not valid JSON. Got: {player_data_raw}"
                )
                continue

            # 2c. Load JSON
            data: dict = json.loads(player_data_raw)

            username: str = data.get("username", "Unknown")
            links: List[str] = data.get("links", [])
            nicknames: List[str] = data.get("nicknames", [])
            platform: str = data.get("platform", "unknown").lower()
            accounts_list: str = data.get("accounts", [])

            # 2d. Build the embed payload
            embed_payload: Dict[str, Any] = self._build_embed(
                identifier=identifier,
                username=username,
                platform=platform,
                nicknames=nicknames,
                accounts_list=accounts_list,
                links=links,
            )

            # 2e. Record that we have published this identifier
            SentCheater.create({"identifier": identifier})

            # 2f. Retrieve all server notifications
            notifications = ServerNotification.where(
                "notification_type", self.notification_type
            ).get()
            if not notifications:
                self.logger.info("No server notification data found.")
                continue

            # 2g. Send messages to each server's channel
            for notification in notifications:
                server_id: int = notification.discord_server_id
                channel_id: int = notification.channel_id

                self.publish_message.send_message_to_channel(
                    server_id=server_id, channel_id=channel_id, message=embed_payload
                )
                self.logger.info(
                    f"Sent message to message queue for server_id={server_id}, channel_id={channel_id}"
                )

    def _build_embed(
        self,
        identifier: str,
        username: str,
        platform: str,
        nicknames: List[str],
        accounts_list: List[str],
        links: List[str],
    ) -> Dict[str, Any]:
        """
        Helper method to build embed data for a 'latest cheater' notification.
        Break out complex logic from main() to keep it clean.
        """
        # If not found, default to 'N/A'
        platform_text: str = self.platform_mapping.get(platform, "N/A")

        account_history_text: str = "```"
        if len(accounts_list) < 1:
            account_history_text += f"- {username}"
        else:
            for account in accounts_list:
                account_history_text += f"- {account}\n"
        account_history_text += "```"

        message_data_fields = [
            {
                "name": "Username",
                "value": username,
                "inline": False,
            },
            {
                "name": "Platform",
                "value": platform_text,
                "inline": False,
            },
            {
                "name": "Nicknames",
                "value": ", ".join(nicknames) if nicknames else username,
                "inline": False,
            },
            {
                "name": "Account History",
                "value": account_history_text,
                "inline": False,
            },
        ]

        for idx, link in enumerate(links):
            message_data_fields.append(
                {"name": f"Evidence URL #{idx}:", "value": link, "inline": False}
            )

        embed_data: Dict[str, Any] = EmbedFactory.create_embed_json(
            title="ISAC v2 - Notification System - Latest Cheater Mark",
            description=("Displays viable information about the latest cheater. "),
            color="red",
            fields=message_data_fields,
            footer="ISAC v2",
        )
        return embed_data
