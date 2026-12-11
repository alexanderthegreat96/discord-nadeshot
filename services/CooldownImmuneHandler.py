import json

from discord.ext import commands

from core.Cache import Cache
from core.Config import Config
from core.EnvParser import is_json
from core.Logger import Logger
from utils.helpers import decode_byes_from_redis
from utils.user_info import UserInfo


class CooldownImmuneHandler:
    """
    ISAC v2: decides whether a user is immune to command cooldowns.

    Ported from the ISAC bot's customised core/CooldownImmune.py:
    1. Look up the cached Discord user record in Redis.
    2. Fall back to the database (UserInfo) when nothing is cached.

    Note:
        The 'enable-reset-cooldowns' option must be set to 'true' in
        'config/bot.json' for this logic to be used by the bot core.
    """

    def __init__(self, ctx: commands.Context, user_id: int = 0) -> None:
        self.ctx: commands.Context = ctx
        self.user_id: int = user_id
        self.user_info: UserInfo = UserInfo(self.user_id)
        self.config: Config = Config()
        self.cache: Cache = Cache()

        cache_key: str = self.config.env().get(
            "DISCORD_USER_DATA_CACHE_KEY", "str", "discord-user"
        )
        self.user_cache_key: str = f"{cache_key}:{self.user_id}"

        self.logger = Logger("cooldown-immune-util").get_logger()

    def is_cooldown_immune(self) -> bool:
        self.logger.info("Checking if user is immune to cooldowns")
        cached_data: dict = self.cache.get_data(self.user_cache_key)
        if not cached_data["status"]:
            self.logger.info("No cached cooldown data")
            return self.user_info.is_cooldown_immune()

        data: str = decode_byes_from_redis(cached_data.get("data"))
        if data and is_json(data):
            self.logger.info("Found cached cooldown data")
            user_data: dict = json.loads(data)
            return user_data["is_cooldown_immune"]

        return False

    def main(self) -> bool:
        """
        Returns:
            bool: True if the user is immune (cooldown bypassed);
                  False if the user must obey the cooldown.
        """
        return self.is_cooldown_immune()
