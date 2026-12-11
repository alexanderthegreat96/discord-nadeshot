from discord.ext.commands import Context
from models.DiscordUser import DiscordUser


class Moderator:
    def __init__(self, ctx: Context, user_id: int = 0):
        self.ctx: Context = ctx
        self.user_id: int = user_id

    def main(self) -> bool:
        user: DiscordUser = DiscordUser.where("discord_user_id", self.user_id).first()
        if not user or user is None:
            return False
        return user.is_moderator()
