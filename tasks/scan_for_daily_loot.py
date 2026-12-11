from discord.ext import commands
import json
from typing import List, Optional, Union

from core.Logger import Logger
from core.Cache import Cache
from services.DiscordApi import DiscordApi
from core.Config import Config
from core.EnvParser import is_json


class ScanForDailyLoot:
    """
    This class scans a designated Discord channel for the daily loot message,
    extracts any image URLs from the latest message, and caches the results.
    """

    def __init__(self, bot: commands.Bot, logger: Logger):
        self.bot: commands.Bot = bot
        self.logger: Logger = logger

        # Instantiate Cache and other API actions
        self.cache: Cache = Cache()
        self.discord_api: DiscordApi = DiscordApi()

        # Load configuration settings
        config: Config = Config()
        self.daily_loot_channel_id: int = config.env().get(
            "DISCORD_DAILY_LOOT_CHANNEL_ID", "int", 0
        )
        # Base key for caching daily loot data; the full key will include the channel ID
        self.daily_loot_cache_key: str = config.env().get(
            "DISCORD_DAILY_LOOT_CACHE_KEY", "str", "daily-loot"
        )

    def grab_daily_loot_message_data(self) -> List[str]:
        """
        Fetch the most recent message from the daily loot channel and extract
        all image URLs from its attachments and embeds.

        Returns:
            A list of image URLs (as strings). If no message is found or an error occurs,
            an empty list is returned.
        """
        image_urls: List[str] = []

        # Fetch the latest message (limit=1)
        result = self.discord_api.get_channel_messages(
            channel_id=self.daily_loot_channel_id, limit=2
        )

        if not result.get("status"):
            self.logger.error(
                f"Failed to fetch messages from channel_id={self.daily_loot_channel_id}. "
                f"Error: {result.get('error')}"
            )
            return image_urls

        messages = result.get("data", [])
        if not messages:
            self.logger.warning(
                f"No messages found in channel_id={self.daily_loot_channel_id}."
            )
            return image_urls
        
        # we used to work with the last message
        # at this point, we wanna grab the last 2 messages
        # because of how the current targeted loot is being shared        
        # we wanna update this and attempt to grab either the last message or the last 2 messages
        last_ones : list = []
        if len(messages) >= 2:
            last_ones.extend([messages[0], messages[1]])
        elif len(messages) == 1:
            last_ones.append(messages[0])
        
        for msg in last_ones:
            # Check attachments for images (e.g. image/png, image/jpeg)
            for attachment in msg.get("attachments", []):
                content_type = attachment.get("content_type", "")
                if content_type.startswith("image/"):
                    image_urls.append(attachment.get("url"))

            # Check embeds for images (optionally, you can also check thumbnails)
            for embed in msg.get("embeds", []):
                if "image" in embed and "url" in embed["image"]:
                    image_urls.append(embed["image"]["url"])
                # Uncomment below if you wish to include embed thumbnails as well:
                # if "thumbnail" in embed and "url" in embed["thumbnail"]:
                #     image_urls.append(embed["thumbnail"]["url"])

        self.logger.info(
            f"Found {len(image_urls)} image(s) in the last message of channel_id="
            f"{self.daily_loot_channel_id}: {image_urls}"
        )
        return image_urls

    def cache_loot_data(self, cache_key: Optional[str] = None) -> None:
        """
        Grab the daily loot message data and cache it for 24 hours.
        If no images are found, nothing is cached.

        Args:
            cache_key (Optional[str]): The key under which to store the data.
                If not provided, a default key will be generated using the channel ID.
        """
        # Use the provided key or generate one from the base key and channel ID
        if cache_key is None:
            cache_key = (
                f"{self.daily_loot_cache_key}:content:{self.daily_loot_channel_id}"
            )

        latest_images = self.grab_daily_loot_message_data()
        if not latest_images:
            self.logger.info("No images found. Will not cache anything.")
            return

        # Cache for 12 hours (43200 seconds)
        store_result = self.cache.set_data(cache_key, json.dumps(latest_images), 43200)
        if not store_result.get("status"):
            self.logger.error(
                f"Issue storing daily loot data: {store_result.get('error')}"
            )
            return

        last_sent_cache_key: str = (
            f"{self.daily_loot_cache_key}:last_sent:{self.daily_loot_channel_id}"
        )
        if self.cache.get_data(last_sent_cache_key).get("status"):
            self.cache.reset_data(last_sent_cache_key)

        self.logger.info("Data cached successfully!")

    def has_message_content_access(self) -> bool:
        """
        True when the app may read message content: either the gateway
        intent is on, or the Message Content switch is enabled in the
        developer portal (which is what REST message fetches depend on).
        """
        if self.bot.intents.message_content:
            return True
        try:
            flags = self.bot.application_flags
            return bool(
                flags.gateway_message_content or flags.gateway_message_content_limited
            )
        except Exception:
            # Flags unknown (not logged in yet): don't block the task.
            return True

    async def main(self) -> None:
        """
        Main task method for scanning daily loot:
          1. Check if loot data is cached.
          2. If not cached or if the cached data is invalid, retrieve new data and cache it.
        """
        self.logger.info("Task: ScanForDailyLoot has started...")

        # Attachments and embeds of other people's messages come back empty
        # unless the app has Message Content access. For REST calls Discord
        # checks the developer-portal switch, not the gateway INTENTS.
        if not self.has_message_content_access():
            self.logger.warning(
                "Task: ScanForDailyLoot skipped: Message Content access is off "
                "for this bot (developer portal), loot images can't be read."
            )
            return

        daily_loot_cache_key: str = (
            f"{self.daily_loot_cache_key}:content:{self.daily_loot_channel_id}"
        )
        self.logger.info(
            f"Checking if loot has been cached under: {daily_loot_cache_key}"
        )

        raw_cached_data = self.cache.get_data(daily_loot_cache_key)
        if not raw_cached_data.get("status"):
            self.logger.info("No cached data found. Caching new loot data...")
            self.cache_loot_data(daily_loot_cache_key)
        else:
            cached_data_raw: Union[str, bytes] = raw_cached_data.get("data")
            if isinstance(cached_data_raw, bytes):
                cached_data_raw = cached_data_raw.decode("utf-8", errors="replace")

            if not is_json(cached_data_raw):
                self.logger.warning(
                    "Cached data is not valid JSON. Re-caching loot data..."
                )
                self.cache_loot_data(daily_loot_cache_key)
            else:
                self.logger.info("Valid loot data found in cache.")
