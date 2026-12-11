from discord.ext import commands
from core.SyncedResponse import SyncedResponse
from utils.discord_server import DiscordServer
from utils.discord_user import DiscordUser
from factory.EmbedFactory import EmbedFactory, DISCORD_COLOR_MAP
from models.ServerNotification import ServerNotification
from core.EnvParser import is_integer
from typing import Optional


class SetCheatersChannel:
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
        endpoint: str = self.input_arguments["set-cheaters-channel"] or None

        if not endpoint:
            await self.response.send(
                "```Something happened. No argument provided. Please run [/dth set-cheaters-channel help]```"
            )
            return

        if endpoint == "help":
            help_embed = EmbedFactory.create_discord_embed(
                {
                    "title": "ISAC v2 - Notification System Helper - Cheaters Notification",
                    "description": "Will show you how to actually use the command when specifying a channel for [latest-cheaters]",
                    "color": DISCORD_COLOR_MAP["blue"],
                    "fields": [
                        {
                            "name": "Usage",
                            "value": "```/dth set-cheaters-channel <insert-channel-id-here>```",
                            "inline": False,
                        },
                        {
                            "name": "How to get the Channel ID?",
                            "value": "```Simply right click on the channel and click on [Copy Channel ID].```",
                            "inline": False,
                        },
                        {
                            "name": "Example",
                            "value": "```/dth set-cheaters-channel 1728762836437467346```",
                            "inline": False,
                        },
                    ],
                    "footer": {"text": "ISAC v2"},
                }
            )

            await self.response.send(help_embed)
            return

        if not is_integer(endpoint):
            await self.response.send(
                "```Error: The Channel ID must be a valid integer. For example: 580899223497677597```"
            )
            return

        channel_id: int = int(endpoint)

        existing_notification = (
            ServerNotification.where("discord_server_id", self.discord_server.server_id)
            .where("notification_type", "latest-cheater")
            .first()
        )

        if existing_notification:
            existing_notification.update({"channel_id": channel_id})

            await self.response.send(
                f"```Updated 'latest-cheater' notification for server {self.discord_server.server_name} with new channel ID: {channel_id}.```"
            )
        else:
            ServerNotification.create(
                {
                    "discord_server_id": self.discord_server.server_id,
                    "channel_id": channel_id,
                    "notification_type": "latest-cheater",
                }
            )
            await self.response.send(
                f"```Created new 'latest-cheater' notification for server: {self.discord_server.server_name} in channel {channel_id}.```"
            )

        return
