from models.DiscordProfile import DiscordProfile
from services.PublishLog import PublishLog
from core.Cache import Cache
from core.Config import Config


class ScanDiscordProfiles:
    def __init__(self, bot, logger):
        self.bot = bot
        self.logger = logger

        self.publish_log = PublishLog()
        self.cache = Cache()
        config = Config()

        self.member_ban_queue: str = config.env().get(
            "REDIS_MEMBER_BAN_QUEUE", "str", "ban-members"
        )

    async def main(self):
        self.logger.info(
            "Task: ScanDiscordProfiles has started. Will start scanning for discord_profiles registered to cheaters  / cheater-companions."
        )
        cheaters = (
            DiscordProfile.where("is_cheater", "=", 1).where("is_boosted", "=", 0).get()
        )
        if cheaters:
            for cheater in cheaters:
                if not cheater.is_banned():
                    enqueue = self.cache.enqueue_item_unique(
                        self.member_ban_queue,
                        str(cheater.discord_user_id),
                        str(cheater.discord_user_id),
                    )
                    if not enqueue["status"]:
                        error: str = (
                            "Unable to send cheater profile to queue: "
                            + enqueue["error"]
                        )
                        self.logger.warning(error)
                        self.publish_log.publish_to_queue(error)
                    else:
                        notify: str = f"Sent cheater profile: {cheater.discord_user_id} to queue: {self.member_ban_queue}"
                        self.logger.info(notify)
                        self.publish_log.publish_to_queue(notify)

        cheater_companions = DiscordProfile.where("is_cheater_companion", "=", 1).get()
        if cheater_companions:
            for cheater_companion in cheater_companions:
                if not cheater_companion.is_banned():
                    enqueue = self.cache.enqueue_item_unique(
                        self.member_ban_queue,
                        str(cheater_companion.discord_user_id),
                        str(cheater_companion.discord_user_id),
                    )
                    if not enqueue["status"]:
                        error: str = (
                            "Unable to send cheater companion profile to queue: "
                            + enqueue["error"]
                        )
                        self.logger.warning(error)
                        self.publish_log.publish_to_queue(error)
                    else:
                        notify: str = f"Sent cheater companion profile: {cheater_companion.discord_user_id} to queue: {self.member_ban_queue}"
                        self.logger.info(notify)
                        self.publish_log.publish_to_queue(notify)
