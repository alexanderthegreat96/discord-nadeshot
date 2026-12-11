import re
import asyncio
from typing import Any, Dict, List, Optional, Tuple, Union

import discord
from discord.ext import commands

from core.SyncedResponse import SyncedResponse
from utils.discord_server import DiscordServer
from utils.discord_user import DiscordUser
from utils.user_info import UserInfo
from services.IsacApi import IsacApiWrapper
from factory.EmbedFactory import EmbedFactory, DISCORD_COLOR_MAP
from factory.LogFactory import LogFactory
from utils.helpers import is_dm
from services.PublishMessage import PublishMessage


def convert_to_title_case(text: str) -> str:
    """
    Replace underscores with spaces and convert the result to title case.
    """
    return re.sub(r"_+", " ", text).title()


def is_negative_number(input_value: Union[str, int, float]) -> bool:
    """
    Check whether the input value represents a negative number.
    """
    try:
        value = float(input_value)
        return value < 0
    except (ValueError, TypeError):
        return False


class Analyze:
    def __init__(
        self,
        bot: commands.Bot,
        ctx: commands.Context,
        args: Optional[Tuple] = None,
        authorization: Optional[List[str]] = None,
        input_arguments: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Initialize the Analyze command handler.
        """
        self.bot: commands.Bot = bot
        self.ctx: commands.Context = ctx
        self.args: Tuple = args or tuple()
        self.authorization: Optional[List[str]] = authorization
        self.input_arguments: Dict[str, Any] = input_arguments or {}

        self.response: SyncedResponse = SyncedResponse(ctx)
        self.discord_server: DiscordServer = DiscordServer(ctx)
        self.discord_user: DiscordUser = DiscordUser(ctx)
        self.user_info: UserInfo = UserInfo(self.discord_user.user_id)
        self.publish_message: PublishMessage = PublishMessage()
        self.isac_api: IsacApiWrapper = IsacApiWrapper()

    def should_global_track(self) -> bool:
        """
        Determine whether to use a global track based on the context and user.
        """
        return is_dm(self.ctx) and self.user_info.is_staff()

    def should_show_private(
        self,
        is_cheater: bool = False,
        is_boosted: bool = False,
        is_cheater_companion: bool = False,
    ) -> bool:
        """
        Determine whether to show private details in the analysis.
        """
        if is_dm(self.ctx) and self.user_info.is_staff():
            return True
        if is_cheater and not is_boosted:
            return True
        if is_cheater_companion:
            return True
        return False

    def create_combo_modal(
        self,
        snapshot_type: str,
        combo: Dict[str, Any],
        show_names: bool = True,
        is_embed: bool = True,
    ) -> Union[discord.Embed, Dict[str, Any]]:
        """
        Create and return an embed or embed JSON containing combo analysis data.

        :param snapshot_type: One of "snapshot", "legacy", or "local" (default).
        :param combo: Dictionary containing combo analysis details.
        :param show_names: Whether to show player names.
        :param is_embed: If True, return a discord.Embed instance; otherwise JSON.
        """
        # Map snapshot types to embed colors.
        color_mapping = {
            "snapshot": DISCORD_COLOR_MAP.get("green", 0x00FF00),
            "legacy": DISCORD_COLOR_MAP.get("purple", 0x800080),
        }
        embed_color: int = color_mapping.get(
            snapshot_type, DISCORD_COLOR_MAP.get("blue", 0x0000FF)
        )

        # Determine player names or a default title.
        if show_names:
            player1 = combo.get("player1", "Unknown")
            player2 = combo.get("player2", "Unknown")
            title_players = f"{player1} vs {player2}"
        else:
            title_players = "Snapshot Data"

        interval = combo.get("interval_in_days", "N/A")

        # Build the code block summary.
        value_lines: List[str] = ["```"]
        percentage_increases: Dict[str, Any] = combo.get("percentage_increases", {})

        for key, value in percentage_increases.items():
            percentage_increase = value.get("percentage_increase", "N/A")
            initial_value = value.get("initial_value", "N/A")
            final_value = value.get("final_value", "N/A")
            hits_data = value.get("hits_data", "N/A")

            if initial_value != final_value:
                if is_negative_number(percentage_increase):
                    value_lines.append(
                        f"{convert_to_title_case(key)} Decreased By {percentage_increase}% from "
                        f"{initial_value} to {final_value}"
                    )
                else:
                    value_lines.append(
                        f"{convert_to_title_case(key)} Increased By {percentage_increase}% from "
                        f"{initial_value} to {final_value} ({hits_data} hits / hour)"
                    )
            else:
                value_lines.append(
                    f"{convert_to_title_case(key)} Did Not Change From {initial_value}"
                )
        value_lines.append("```")
        value_data = "\n".join(value_lines)

        modal_title = f"{title_players} - {snapshot_type.capitalize()}"
        fields = [
            {"name": "Interval In Days", "value": str(interval), "inline": False},
            {"name": "Analysis Results", "value": value_data, "inline": False},
        ]
        footer = {"text": "ISAC v2"}

        if is_embed:
            embed_data = {
                "title": modal_title,
                "color": embed_color,
                "fields": fields,
                "footer": footer,
            }
            return EmbedFactory.create_discord_embed(embed_data)
        else:
            return EmbedFactory.create_embed_json(
                title=modal_title, color=embed_color, fields=fields, footer=footer
            )

    async def build_analysis_modals(
        self, snapshot_type: str, player_data: List[Dict[str, Any]], show_names: bool
    ) -> None:
        """
        Iterate over player data and send a modal (embed or JSON) for each.

        :param snapshot_type: Type of snapshot (e.g., "local", "snapshot", or "legacy").
        :param player_data: A list of dictionaries containing player combo data.
        :param show_names: Whether player names should be displayed.
        """
        if not player_data:
            return

        sent_from_dm: bool = is_dm(self.ctx)
        for player in player_data:
            modal = self.create_combo_modal(
                snapshot_type=snapshot_type,
                combo=player,
                show_names=show_names,
                is_embed=sent_from_dm,  # If DM, use embed; otherwise JSON.
            )
            if sent_from_dm:
                await self.response.send(modal)
                await asyncio.sleep(0.8)
            else:
                # Send the modal as a DM message to the user.
                self.publish_message.send_dm_message(self.ctx.author.id, modal)

    async def main(self) -> None:
        """
        Main execution function for the analyze command.
        Validates inputs, calls the API, and sends analysis modals based on results.
        """
        if not self.input_arguments.get("analyze"):
            await self.response.send(
                "```Something went wrong. You failed to provide arguments. Please run: [/dth analyze help].```"
            )
            return

        # Check for help command.
        if "help" in self.input_arguments:
            help_embed = discord.Embed(
                title="ISAC v2 Helper",
                description="Showcases how to use the analyze command.",
                color=discord.Color.blue(),
            )
            help_embed.add_field(
                name="/dth analyze",
                value=(
                    "```Uses the core API to perform analysis\n"
                    "Usage:\n"
                    "/dth analyze <username> (defaults to uplay)\n"
                    "/dth analyze psn <username>\n"
                    "/dth analyze xbox <username> / [username with spaces]\n"
                    "Example:\n"
                    " - /dth analyze hackologist\n"
                    " - /dth analyze xbox plumconch836\n"
                    " - /dth analyze xbox [im a player]\n"
                    " - /dth analyze psn panicpani\n"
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
            username = self.input_arguments.get("analyze")

        if not username:
            await self.response.send("```Error: No username / platform provided!```")
            return

        # Handle encapsulated usernames (e.g., with '[').
        if any("[" in arg for arg in self.args):
            username = username.replace("_", " ")

        analyze_info = EmbedFactory.create_discord_embed(
            {
                "title": "ISAC v2 - Snapshot Analysis System",
                "description": (
                    "Uses the snapshot processor to analyze statistical differences between snapshots."
                ),
                "color": DISCORD_COLOR_MAP["blue"],
                "fields": [
                    {
                        "name": "Discord Username",
                        "value": self.discord_user.full_username,
                        "inline": False,
                    },
                    {
                        "name": "Platform",
                        "value": friendly_platform,
                        "inline": False,
                    },
                    {
                        "name": "Analysis Requested For",
                        "value": username,
                        "inline": False,
                    },
                ],
                "footer": {"text": "ISAC v2"},
            }
        )

        await self.ctx.channel.send(embed=analyze_info)

        # # Inform the channel that the analysis has started.
        # await self.ctx.channel.send(
        #     f"```Snapshot Analysis for: [{username}] on [{friendly_platform}] started. Please wait...```"
        # )

        # Configure the API for the desired platform.
        self.isac_api.set_platform(platform)

        # Query the API for player data.
        player_data_response: Dict[str, Any] = self.isac_api.track_by_username(
            username, reverse_search=self.should_global_track()
        )
        if not player_data_response.get("status"):
            await self.response.send("```Unable to query player data. Wrong name.```")
            return

        identifier: str = player_data_response["data"]["identifier"]
        is_cheater: bool = player_data_response["data"].get("isCheater", False)
        is_cheater_companion: bool = player_data_response["data"].get(
            "isCheaterCompanion", False
        )
        is_boosted: bool = player_data_response["data"].get("isBoosted", False)
        show_names: bool = self.should_show_private(
            is_cheater, is_boosted, is_cheater_companion
        )
        is_dm_msg: bool = is_dm(self.ctx)

        # Call the analyze API.
        analysis_response: Dict[str, Any] = self.isac_api.analyze(identifier)
        if not analysis_response.get("status"):
            await self.response.send(
                "There was an issue performing analysis. Most likely, no data was found."
            )
            return

        log_factory: LogFactory = LogFactory(
            log_type="analyze",
            command="analyze",
            platform=platform,
            query_str=username,
            identifier=player_data_response["data"]["identifier"],
            server_id=self.discord_server.server_id,
            server_name=self.discord_server.server_name,
            user_id=self.discord_user.user_id,
            user_name=self.discord_user.username,
            is_cheater=player_data_response["data"]["isCheater"],
            is_boosted=player_data_response["data"]["isBoosted"],
            is_cheater_companion=player_data_response["data"]["isCheaterCompanion"],
        )
        log_factory.log_to_database()

        local_data: Dict[str, Any] = analysis_response["data"].get("local", {})
        snap_data: Dict[str, Any] = analysis_response["data"].get("snap", {})
        legacy_snap: Dict[str, Any] = analysis_response["data"].get("legacy_snap", {})

        # Process and send analysis modals for each data type.
        if not local_data.get("status"):
            await self.response.send("```No local data found for this player.```")
        else:
            await self.build_analysis_modals(
                "local", local_data.get("data", []), show_names
            )
            if not is_dm_msg:
                await self.response.send(
                    "```The snapshot analysis of type [local] will be sent to your DMs. Please wait a few seconds.```"
                )

        if not snap_data.get("status"):
            await self.response.send("```No snapshot data found for this player.```")
        else:
            await self.build_analysis_modals(
                "snapshot", snap_data.get("data", []), show_names
            )
            if not is_dm_msg:
                await self.response.send(
                    "```The snapshot analysis of type [weekly-snapshot] will be sent to your DMs. Please wait a few seconds.```"
                )

        if not legacy_snap.get("status"):
            await self.response.send(
                "```No legacy snapshot data found for this player.```"
            )
        else:
            await self.build_analysis_modals(
                "legacy", legacy_snap.get("data", []), show_names
            )

            if not is_dm_msg:
                await self.response.send(
                    "```The snapshot analysis of type [legacy] will be sent to your DMs. Please wait a few seconds.```"
                )
