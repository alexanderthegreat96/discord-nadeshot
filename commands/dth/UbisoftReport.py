from discord.ext import commands
from core.SyncedResponse import SyncedResponse
from utils.discord_server import DiscordServer
from utils.discord_user import DiscordUser
from services.QueueMessageProcessor import QueueMessageProcessor
from services.PublishLog import PublishLog
from services.IsacApi import IsacApiWrapper
from core.Logger import Logger
import discord
from typing import Optional, Dict, Any
import json


class UbisoftReport:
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

        self.logger: Logger = Logger("Ubisoft-Report").get_logger()

        self.response: SyncedResponse = SyncedResponse(ctx)
        self.discord_server: DiscordServer = DiscordServer(ctx)
        self.discord_user: DiscordUser = DiscordUser(ctx)

        self.queue_message_processor: QueueMessageProcessor = QueueMessageProcessor(
            self.logger
        )
        self.isac_api: IsacApiWrapper = IsacApiWrapper()
        self.publish_log: PublishLog = PublishLog()

    async def main(self) -> None:
        """
        Main execution function for the ubisoft-report command.
        Validates the user input and send the request to a report queue
        """
        if not self.input_arguments.get("ubisoft-report"):
            await self.response.send(
                "```Something went wrong. You failed to provide arguments. Please run: [/dth ubisoft-report help].```"
            )
            return

        # Check for help command.
        if "help" in self.input_arguments:
            help_embed = discord.Embed(
                title="ISAC v2 Helper",
                description="Showcases how to use the Ubisoft Report command.",
                color=discord.Color.blue(),
            )
            help_embed.add_field(
                name="/dth ubisoft-report",
                value=(
                    "```Uses the core API to send cheater data to Ubisoft.\n"
                    "Usage:\n"
                    "/dth ubisoft-report <username> (defaults to uplay)\n"
                    "/dth ubisoft-report psn <username>\n"
                    "/dth ubisoft-report xbox <username> / [username with spaces]\n"
                    "Example:\n"
                    " - /dth ubisoft-report hackologist\n"
                    " - /dth ubisoft-report xbox plumconch836\n"
                    " - /dth ubisoft-report xbox [im a player]\n"
                    " - /dth ubisoft-report psn panicpani\n"
                    "IMPORTANT:\n"
                    " - DO NOT USE [] unless the username contains spaces. This happens normally on xbox."
                    "```"
                ),
                inline=False,
            )
            await self.response.send(help_embed)
            return

        # Map input arguments to platform details.
        platform_mapping: Dict[str, Dict[str, Any]] = {
            "pc": {
                "platform": "uplay",
                "friendly": "PC / Ubisoft Connect",
                "color": discord.Color.blue(),
            },
            "xbox": {
                "platform": "xbl",
                "friendly": "XBOX LIVE",
                "color": discord.Color.dark_green(),
            },
            "psn": {
                "platform": "psn",
                "friendly": "Playstation Network",
                "color": discord.Color.dark_blue(),
            },
        }

        # Determine which platform flag was passed.
        selected_key: Optional[str] = next(
            (key for key in platform_mapping if key in self.input_arguments), None
        )

        if selected_key:
            platform_info = platform_mapping[selected_key]
            platform = platform_info["platform"]
            friendly_platform = platform_info["friendly"]
            embed_color = platform_info["color"]
            username = self.input_arguments[selected_key]
        else:
            # Default to PC (uplay) if no specific platform is provided.
            platform = platform_mapping["pc"]["platform"]
            friendly_platform = platform_mapping["pc"]["friendly"]
            embed_color = platform_mapping["pc"]["color"]
            username = self.input_arguments.get("ubisoft-report")

        if not username:
            await self.response.send("```Error: No username / platform provided!```")
            return

        # Handle encapsulated usernames (e.g., with '[').
        if any("[" in arg for arg in self.args):
            username = username.replace("_", " ")

        self.isac_api.set_platform(platform)
        call_isac: dict = self.isac_api.track_by_username(username)

        if "status" not in call_isac or not call_isac["status"]:
            await self.response.send(
                "```Unable to retrieve data for the username / platform combo. Please revise and try again.```"
            )
            return

        if not call_isac["data"]["isCheater"]:
            await self.response.send(
                "```Cannot submit a report request. Player is NOT a confirmed cheater.```"
            )
            return

        if call_isac["data"]["isCheater"] and call_isac["data"]["isBoosted"]:
            await self.response.send(
                "```This is a boosted account. Reports are not possible. Player has to be a Confirmed Cheater.```"
            )
            return

        if len(call_isac["data"]["links"]) < 1:
            await self.response.send(
                "```No viable evidence in the form of links has been found. Attempt to submit evidence and try again.```"
            )
            return

        identifier: str = call_isac["data"]["identifier"]
        report_info: dict = {
            "discord_user_id": self.discord_user.user_id,
            "identifier": identifier,
            "platform": platform,
        }

        send_to_queue = self.queue_message_processor.send_to_queue(
            queue_name_env_key="REDIS_UBISOFT_REPORT_QUEUE",
            item=json.dumps(report_info),
            is_unique=True,
            item_id=identifier,
        )

        if send_to_queue["status"]:
            await self.response.send(
                "```Thank you! Your report request has been enqueued. It might take some time until the processor reaches it. You will be notified via DM about it's status.```"
            )
            return
        else:
            await self.response.send(
                "```Something went wrong. Please try again later.```"
            )
            self.publish_log.publish_to_queue(
                f"```Unable to send the report data to queue. Error: {send_to_queue.get('error')}```"
            )
            return
