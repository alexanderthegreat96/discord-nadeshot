import discord
from discord.ext import commands
from core.SyncedResponse import SyncedResponse
from utils.discord_server import DiscordServer
from utils.discord_user import DiscordUser
from services.VendorReset import VendorReset
from typing import Optional


class Search:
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
        self.vendorReset = VendorReset()

    async def main(self):
        keyword = self.input_arguments["search"]

        # handle spaces using []
        arg_input = list(self.args)
        encapsulated = False
        if len(arg_input):
            for arg in arg_input:
                if "[" in arg:
                    encapsulated = True

        if encapsulated:
            keyword = keyword.replace("_", " ")

        scout = [
            self.vendorReset.searchGearText(name=keyword),
            self.vendorReset.searchGearText(brand=keyword),
            self.vendorReset.searchGearText(talent=keyword),
        ]

        flattened_results = extract_results(scout, {"found-gear", "found-weapons"})

        # Handle gear results
        if flattened_results["found-gear"]:
            gear_embed = discord.Embed(
                title=f"Gear found for: {keyword}",
                description="\n".join(flattened_results["found-gear"]),
                color=discord.Color.green(),
            )
            await self.response.send(gear_embed)
        else:
            await self.response.send("```Unable to find gear for your query.```")

        # Handle weapon results
        if flattened_results["found-weapons"]:
            weapon_embed = discord.Embed(
                title=f"Weapons found for: {keyword}",
                description="\n".join(flattened_results["found-weapons"]),
                color=discord.Color.red(),
            )
            await self.response.send(weapon_embed)
        else:
            await self.response.send("```Unable to find weapons.```")


def extract_results(data, target_keys):
    """
    Recursively extracts and flattens values for specified keys from nested dictionaries and lists.

    :param data: The input data (dict, list, or other).
    :param target_keys: A set of keys to look for.
    :return: A dictionary containing flattened results for each key in target_keys.
    """
    results = {key: [] for key in target_keys}

    if isinstance(data, dict):
        for key, value in data.items():
            if key in target_keys:
                # Append the values if they match the target keys
                if isinstance(value, list):
                    results[key].extend(value)
                else:
                    results[key].append(value)
            else:
                # Recurse into other dictionary values
                sub_results = extract_results(value, target_keys)
                for sub_key in target_keys:
                    results[sub_key].extend(sub_results[sub_key])
    elif isinstance(data, list):
        for item in data:
            # Recurse into list items
            sub_results = extract_results(item, target_keys)
            for sub_key in target_keys:
                results[sub_key].extend(sub_results[sub_key])

    return results
