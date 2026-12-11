from utils.member_wrapper import MemberWrapper
from utils.guild_wrapper import GuildWrapper
from services.MemberVersioning import MemberVersioning
from core.Logger import Logger


class OnMemberJoin:
    def __init__(self, member, bot):
        self.member = member
        self.bot = bot

        self.logger = Logger("Event: OnMemberJoin").get_logger()
        self.member_wrapper = MemberWrapper(self.member)
        self.guild_wrapper = GuildWrapper(self.member_wrapper.get_guild())

        self.member_versioning: MemberVersioning = MemberVersioning(
            self.member_wrapper, self.logger
        )

    async def main(self):
        self.logger.success(
            f"Member: {self.member_wrapper.get_name()} has joined: {self.guild_wrapper.get_guild_name()}"
        )

        self.member_versioning.main()
        self.member_versioning.set_subscription()
