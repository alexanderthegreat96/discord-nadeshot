import asyncio
from discord.ext import commands
from core.Logger import Logger
from models.DiscordProfile import DiscordProfile
from services.IsacApi import IsacApiWrapper
from core.Cache import Cache
from core.Config import Config


class SyncDiscordProfiles:
    def __init__(
        self,
        bot: commands.Bot,
        logger: Logger,
        max_concurrent_batches: int = 3,
        max_concurrent_updates: int = 10,
    ):
        self.bot = bot
        self.logger = logger
        self.isac = IsacApiWrapper()
        self.cache = Cache()
        config = Config()
        self.isac_api_cache_key = config.env().get(
            "ISAC_API_REDIS_KEY", "string", "isac-v2-api"
        )

        # concurrency limits
        self.batch_sem = asyncio.Semaphore(max_concurrent_batches)
        self.update_sem = asyncio.Semaphore(max_concurrent_updates)

    async def fetch_batch(self, batch_identifiers, platform: str):
        """Fetch a batch from ISAC for a specific platform."""
        self.logger.info(
            f"[{platform}] Fetching batch of {len(batch_identifiers)} identifiers…"
        )
        self.isac.set_platform(platform)
        result = self.isac.get_multiple_by_identifiers(batch_identifiers)
        if not result or not result.get("status"):
            self.logger.warning(
                f"[{platform}] Failed to fetch for: {batch_identifiers}"
            )
            return []

        # stamp the platform on each returned player record:
        for p in result["players"]:
            p["platform"] = platform

        return result["players"]

    async def _process_player(self, player_data, identifiers_map):
        async with self.update_sem:
            identifier = player_data["identifier"]
            profile = identifiers_map.get((identifier, player_data["platform"]))
            if not profile:
                self.logger.warning(
                    f"No profile for {identifier}@{player_data['platform']}"
                )
                return

            # update and save
            profile.platform = player_data["platform"]
            profile.is_cheater = player_data.get("isCheater", False)
            profile.is_cheater_companion = player_data.get("isCheaterCompanion", False)
            profile.is_boosted = player_data.get("isBoosted", False)
            profile.save()

            self.logger.success(
                f"Synced: {profile.registered_username} on {profile.platform}"
            )

    async def _process_batches_for_platform(self, platform, profiles):
        # build a quick lookup from (identifier, platform) to model
        identifiers_map = {(p.identifier, p.platform): p for p in profiles}

        # split into batches of, say, 10
        batch_size = 10
        batches = [
            [p.identifier for p in profiles][i : i + batch_size]
            for i in range(0, len(profiles), batch_size)
        ]

        # for each batch, fetch+process with the right platform tag
        await asyncio.gather(
            *(
                self._process_batch(batch, identifiers_map, platform)
                for batch in batches
            ),
            return_exceptions=True,
        )

    async def _process_batch(self, batch, identifiers_map, platform):
        async with self.batch_sem:
            players = await self.fetch_batch(batch, platform)
            if not players:
                return
            # update in parallel
            await asyncio.gather(
                *(self._process_player(p, identifiers_map) for p in players),
                return_exceptions=True,
            )

    async def main(self):
        self.logger.info("Task: SyncDiscordProfiles started…")
        # fetch *all* profiles once
        all_profiles = DiscordProfile.get()
        if not all_profiles:
            self.logger.info("No profiles found. Exiting…")
            return

        # figure out which platforms you care about
        platforms = {"uplay", "psn", "xbl"}

        # for each platform, filter and kick off its own sub‐sync
        await asyncio.gather(
            *(
                self._process_batches_for_platform(
                    platform, [p for p in all_profiles if p.platform == platform]
                )
                for platform in platforms
            ),
            return_exceptions=True,
        )

        self.logger.info("Task: SyncDiscordProfiles completed.")
