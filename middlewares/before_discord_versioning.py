from utils.guild_wrapper import GuildWrapper
from utils.user_wrapper import UserWrapper
from services.ServerVersioning import ServerVersioning
from services.UserVersioning import UserVersioning
from discord.ext.commands import Context
from core.Config import Config
from core.EnvParser import EnvParser
from core.Logger import Logger
import inspect


class BeforeDiscordVersioning:
    def __init__(self, ctx: Context, command_data: dict = None) -> None:
        self.server = GuildWrapper(ctx.guild)
        self.user = UserWrapper(ctx.author)
        self.context: Context = ctx
        self.command_data: dict = command_data

        self.config: EnvParser = Config().env()
        self.logger: Logger = Logger(
            name="Middlewares: [before_discord_versioning]"
        ).get_logger()

        self.current_class = self.__class__.__name__
        self.current_method = inspect.currentframe().f_code.co_name

        self.server_versioning = ServerVersioning(self.server, self.logger)
        self.user_versioning = UserVersioning(self.user, self.logger)

    def main(self) -> dict:
        self.server_versioning.main()
        self.user_versioning.main()

        return {"status": True}
