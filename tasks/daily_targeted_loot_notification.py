from discord.ext import commands
import json
import pendulum

from core.Logger import Logger
from core.Cache import Cache
from services.DiscordApi import DiscordApi
from core.Config import Config
from core.EnvParser import is_json
from services.PublishMessage import PublishMessage
from models.ServerNotification import ServerNotification


class DailyTargetedLootNotification:
    def __init__(self, bot: commands.Bot, logger: Logger):
        self.bot: commands.Bot = bot
        self.logger: Logger = logger

        # Instantiate Cache and other API actions
        self.cache: Cache = Cache()
        self.discord_api: DiscordApi = DiscordApi()
        self.publish_message: PublishMessage = PublishMessage()

        # Load configuration settings
        config: Config = Config()
        self.daily_loot_channel_id: int = config.env().get(
            "DISCORD_DAILY_LOOT_CHANNEL_ID", "int", 0
        )
        # Base key for caching daily loot data; the full key will include the channel ID
        self.daily_loot_cache_key: str = config.env().get(
            "DISCORD_DAILY_LOOT_CACHE_KEY", "str", "daily-loot"
        )

        # Notification type for this
        self.notification_type: str = "daily-targeted-loot"

    async def main(self):
        self.logger.info("Task: DailyTargetedLootNotification has started...")

        # Construct the cache keys
        last_sent_cache_key: str = (
            f"{self.daily_loot_cache_key}:last_sent:{self.daily_loot_channel_id}"
        )
        loot_content_cache_key: str = (
            f"{self.daily_loot_cache_key}:content:{self.daily_loot_channel_id}"
        )
        last_sent_raw = self.cache.get_data(last_sent_cache_key)

        current_date = pendulum.now()

        if last_sent_raw.get("status"):
            allowed_date_str = last_sent_raw.get("data")
            if isinstance(allowed_date_str, bytes):
                allowed_date_str = allowed_date_str.decode("utf-8", errors="replace")

            try:
                allowed_date = pendulum.parse(allowed_date_str)
            except Exception as e:
                self.logger.error(
                    f"Error parsing allowed date '{allowed_date_str}': {e}"
                )
                allowed_date = None

            if allowed_date:
                self.logger.info(
                    f"Next allowed notification time: {allowed_date.to_iso8601_string()}"
                )

                if current_date < allowed_date:
                    hours_remaining = allowed_date.diff(current_date).in_hours()
                    self.logger.info(
                        f"{hours_remaining} hour(s) remaining until next allowed notification."
                    )
                    self.logger.info(
                        "A targeted loot notification was sent recently; skipping new notification."
                    )
                    return

        # Continue with notification logic if no recent notification exists.
        loot_data = self.cache.get_data(loot_content_cache_key)
        if not loot_data["status"]:
            self.logger.info(
                "No cached loot data found. Operation will re-run and check for cached data again."
            )
            return

        loot_data_raw = loot_data.get("data")
        if isinstance(loot_data_raw, bytes):
            loot_data_raw = loot_data_raw.decode("utf-8", errors="replace")

        if not is_json(loot_data_raw):
            self.logger.info(
                f"Skipped loot data because its cached data is not valid JSON. Got: {loot_data_raw}"
            )
            return

        loot_data_links: list = json.loads(loot_data_raw)
        message_data = (
            "ISAC v2 - Notification System - Daily Targeted Loot\n"
            + "\n".join(loot_data_links)
        )

        notifications = ServerNotification.where(
            "notification_type", self.notification_type
        ).get()
        if not notifications:
            self.logger.info("No server notification data found.")
            return

        # Update the cache with the next allowed notification time (10 hours from now)
        self.cache.set_data(
            last_sent_cache_key, current_date.add(hours=11).to_iso8601_string(), 36000
        )

        for notification in notifications:
            server_id: int = notification.discord_server_id
            channel_id: int = notification.channel_id

            self.publish_message.send_message_to_channel(
                server_id=server_id, channel_id=channel_id, message=message_data
            )
            self.logger.info(
                f"Sent message to message queue for server_id={server_id}, channel_id={channel_id}"
            )
