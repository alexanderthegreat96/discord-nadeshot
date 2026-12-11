import discord
from discord.ext import commands
from core.SyncedResponse import SyncedResponse
from utils.discord_server import DiscordServer
from utils.discord_user import DiscordUser

from services.Kill import Kill as KillService
from typing import Optional


class Kill:
    def __init__(
        self,
        bot: commands.Bot,
        ctx: commands.Context,
        args: Optional[tuple] = None,
        authorization: Optional[list] = None,
        input_arguments: Optional[dict] = None,
    ) -> None:
        self.bot: commands.Bot = bot
        self.ctx: commands.Context = ctx
        self.authorization: list = authorization
        self.args: tuple = args
        self.input_arguments: dict = input_arguments

        self.response: SyncedResponse = SyncedResponse(ctx)
        self.discord_server: DiscordServer = DiscordServer(ctx)
        self.discord_user: DiscordUser = DiscordUser(ctx)

    async def main(self) -> None:
        who: str = self.input_arguments.get("kill", "")

        if not who:
            await self.response.send(
                "```You did not give me a target. Try again and give me a name. Example: /dth kill mike```"
            )
            return

        if who.startswith("<@") and who.endswith(">"):
            # Remove <@ and > and possible !
            user_id = who.replace("<@!", "").replace("<@", "").replace(">", "")

            # get_member only sees cached members (SERVER_MEMBERS intent);
            # fall back to asking Discord directly.
            target_user = None
            if user_id.isdigit() and self.ctx.guild:
                target_user = self.ctx.guild.get_member(int(user_id))
                if target_user is None:
                    try:
                        target_user = await self.ctx.guild.fetch_member(int(user_id))
                    except discord.HTTPException:
                        target_user = None
            if target_user:
                who = target_user.display_name
            else:
                who = f"Unknown User ({user_id})"

        kill: KillService = KillService(who)

        await self.response.send(f"```{kill.seek()}```")
        await self.response.send(f"```{kill.target()}```")
        await self.response.send(f"```{kill.find()}```")
        await self.response.send(f"```{kill.lock()}```")
        await self.response.send(f"```{kill.fire()}```")
        await self.response.send(f"```{kill.eliminate()}```")
        await self.response.send(f"```{kill.congratulate()}```")
