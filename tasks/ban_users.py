from discord.ext import commands
from core.Logger import Logger
from core.Cache import Cache
from core.Config import Config
from services.PublishLog import PublishLog
from models.BannedUser import BannedUser
from core.EnvParser import is_integer
from services.DiscordApi import DiscordApi
from utils.user_info import UserInfo
from models.DiscordUser import DiscordUser


class BanUsers:
    def __init__(self, bot: commands.Bot, logger: Logger):
        self.bot: commands.Bot = bot
        self.logger: Logger = logger
        config = Config()
        self.cache = Cache()

        self.publish_logs = PublishLog()
        self.queue_name: str = config.env().get(
            "REDIS_MEMBER_BAN_QUEUE", "str", "ban-members"
        )
        self.root_discord_user_id: int = config.env().get(
            "ROOT_DISCORD_USER_ID", "int", 0
        )
        self.discord_api: DiscordApi = DiscordApi()

    def process_queue(self):
        """Process the Redis queue in a separate thread."""
        members = []

        def process_msg(data):
            if data and is_integer(data):
                members.append(data)
                self.logger.info(f"Message processed from queue: {data}")

        self.cache.process_queue(self.queue_name, process_msg, True)

        if members:
            for member in members:
                if not BannedUser.where("discord_user_id", "=", int(member)).first():
                    try:
                        reason: str = "In breach of the rules. Cheaters and Cheater companions are not allowed to use the system."
                        BannedUser.create(
                            {
                                "discord_user_id": int(member),
                                "reason": reason,
                                "author_id": 0,
                                "is_permanent": 1,
                            }
                        )

                        user_info: UserInfo = UserInfo(int(member))
                        user_data: DiscordUser = user_info.get_user_data()

                        discord_user_name: str = (
                            user_data.discord_user_name if user_data else "N/A"
                        )

                        message: str = f"User: {discord_user_name} was banned from using ISAC. Reason: {reason}"

                        # show a success message
                        self.logger.success(message)
                        # Send this to the discord log channel as well
                        self.publish_logs.publish_to_queue(message)
                        # Dm the banned user
                        self.discord_api.send_dm(
                            int(member),
                            f"You have been banned from using ISAC. Reason: {reason}",
                        )

                    except Exception as e:
                        err = (
                            "Unable to ban user:"
                            + str(int(member))
                            + ". Error: "
                            + str(e)
                        )
                        self.logger.error(err)
                        self.publish_logs.publish_to_queue(err)
        else:
            self.logger.info("No users to ban.")

    async def main(self):
        # Ban Users will process elements from Redis
        self.logger.info(
            f"Task: BanUsers has started. Will start processing queue: {self.queue_name}"
        )
        self.process_queue()
