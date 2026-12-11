import re
from typing import Optional, Dict

import discord
import requests
from discord.ext import commands

from core.SyncedResponse import SyncedResponse
from services.ProtoTrack import ProtoTrack
from utils.discord_server import DiscordServer
from utils.discord_user import DiscordUser

_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _rotation_embed(
    loot_data, title: str = "Prototype & Exotic Tracker"
) -> discord.Embed:
    description = (
        f"**Rotation:** {loot_data.rotation_label}\n"
        f"**Date:** {loot_data.date}\n\n"
        f"**Data provided by ProtoTrack:**\n"
        f"🔗 [Prototype & Exotic Tracker](https://prototrack.gg/target-loot/target-loot.php)\n"
        f"🔗 [Prototype & Exotic Analytics](https://prototrack.gg/target-loot/target-loot-analytics.php)"
    )

    embed = discord.Embed(
        title=title,
        description=description,
        color=discord.Color.gold(),
    )

    missions_text = ""
    for mission in loot_data.missions:
        priority_icon = "⭐ " if mission.priority_target_loot else ""
        missions_text += (
            f"{priority_icon}**{mission.name} ({mission.short})**\n"
            f"└ {mission.loot} *( {mission.category} )*\n\n"
        )

    if missions_text:
        embed.add_field(name="Missions", value=missions_text.strip(), inline=False)

    weapon_caches = (
        ", ".join(loot_data.vendor_caches.weapon_caches)
        if loot_data.vendor_caches.weapon_caches
        else "None"
    )
    gear_caches = (
        ", ".join(loot_data.vendor_caches.gear_caches)
        if loot_data.vendor_caches.gear_caches
        else "None"
    )

    embed.add_field(name="Weapon Caches", value=weapon_caches, inline=True)
    embed.add_field(name="Gear Caches", value=gear_caches, inline=True)
    embed.set_footer(text=f"ISAC v2 • Last Updated: {loot_data.updated_at}")

    return embed


class Proto:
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
        self.input_arguments: dict = input_arguments or {}

        self.response: SyncedResponse = SyncedResponse(ctx)
        self.discord_server: DiscordServer = DiscordServer(ctx)
        self.discord_user: DiscordUser = DiscordUser(ctx)

    async def main(self) -> None:
        # stats checked before help so "stats help" routes to the stats helper
        if "stats" in self.input_arguments:
            key = self.input_arguments.get("stats")
            if key == "help":
                await self._handle_stats_help()
            else:
                await self._handle_stats(key)
            return

        if "help" in self.input_arguments:
            await self._handle_help()
            return

        if "date" in self.input_arguments:
            await self._handle_date(self.input_arguments["date"])
            return

        if "history" in self.input_arguments:
            await self._handle_history()
            return

        await self._handle_current()

    # ── Help ─────────────────────────────────────────────────────────────────

    async def _handle_help(self) -> None:
        embed = discord.Embed(
            title="ISAC v2 Helper — /dth proto",
            description="Shows Prototype & Exotic Tracker data from ProtoTrack.",
            color=discord.Color.blue(),
        )
        embed.add_field(
            name="Usage",
            value=(
                "```"
                "/dth proto                          — current rotation\n"
                "/dth proto date YYYY-MM-DD          — specific archived date\n"
                "/dth proto history                  — last 7 recorded rotations\n"
                "/dth proto stats                    — all-time loot statistics\n"
                "/dth proto stats <key>              — details for a specific item\n"
                "/dth proto stats help               — list all searchable loot items\n"
                "/dth proto help                     — this message"
                "```"
            ),
            inline=False,
        )
        embed.add_field(
            name="Stats Search Examples",
            value=(
                "```"
                "/dth proto stats electrique\n"
                "/dth proto stats walker\n"
                "/dth proto stats [walker, harris & co]\n"
                "/dth proto stats concentrated-company\n"
                "/dth proto stats gear-mods\n"
                "/dth proto stats shotgun"
                "```"
            ),
            inline=False,
        )
        embed.set_footer(text="ISAC v2 • Powered by ProtoTrack")
        await self.response.send(embed)

    # ── Current rotation ─────────────────────────────────────────────────────

    async def _handle_current(self) -> None:
        try:
            tracker = ProtoTrack()
            api_response = tracker.get_data()
        except requests.exceptions.RequestException:
            await self.response.send(
                "```Unable to fetch Prototype & Exotic data. The API might be offline.```"
            )
            return

        if not api_response.success:
            await self.response.send(
                "```The API returned an unsuccessful response. Please try again later.```"
            )
            return

        await self.response.send(_rotation_embed(api_response.data))

    # ── Specific date ─────────────────────────────────────────────────────────

    async def _handle_date(self, date: str) -> None:
        if not date or not _DATE_RE.match(date):
            await self.response.send(
                "```Invalid date format. Use YYYY-MM-DD, e.g. /dth proto date 2026-10-01```"
            )
            return

        try:
            tracker = ProtoTrack()
            api_response = tracker.get_data_by_date(date)
        except requests.exceptions.RequestException:
            await self.response.send(
                "```Unable to fetch Prototype & Exotic data. The API might be offline.```"
            )
            return

        if not api_response.success:
            await self.response.send(
                f"```No rotation data found for {date}. "
                f"The archive covers dates from 2026-04-21 onwards.```"
            )
            return

        await self.response.send(
            _rotation_embed(api_response.data, title=f"Prototype & Exotic Tracker — {date}")
        )

    # ── History ───────────────────────────────────────────────────────────────

    async def _handle_history(self) -> None:
        try:
            tracker = ProtoTrack()
            api_response = tracker.get_history()
        except requests.exceptions.RequestException:
            await self.response.send(
                "```Unable to fetch history data. The API might be offline.```"
            )
            return

        if not api_response.success:
            await self.response.send(
                "```The API returned an unsuccessful response. Please try again later.```"
            )
            return

        hist = api_response.data

        embed = discord.Embed(
            title="Prototype & Exotic Tracker — History",
            description=(
                f"```"
                f"Days Tracked : {hist.total_days}\n"
                f"Archive      : {hist.first_date or 'N/A'} → {hist.last_date or 'N/A'}\n"
                f"```"
            ),
            color=discord.Color.dark_gold(),
        )

        for rotation in hist.rotations[:7]:
            lines = []
            for m in rotation.missions:
                priority = "* " if m.priority_target_loot else ""
                lines.append(f"{priority}{m.short} : {m.loot or '—'}")

            weapon_str = (
                ", ".join(rotation.vendor_caches.weapon_caches)
                if rotation.vendor_caches.weapon_caches
                else "—"
            )
            gear_str = (
                ", ".join(rotation.vendor_caches.gear_caches)
                if rotation.vendor_caches.gear_caches
                else "—"
            )
            lines.append(f"Weapons : {weapon_str}")
            lines.append(f"Gear    : {gear_str}")

            embed.add_field(
                name=f"{rotation.date} — {rotation.rotation_label}",
                value="```\n" + "\n".join(lines) + "\n```",
                inline=False,
            )

        embed.set_footer(text="ISAC v2 • Powered by ProtoTrack • Showing last 7 rotations")
        await self.response.send(embed)

    # ── Statistics help ───────────────────────────────────────────────────────

    async def _handle_stats_help(self) -> None:
        try:
            tracker = ProtoTrack()
            api_response = tracker.get_stats()
        except requests.exceptions.RequestException:
            await self.response.send(
                "```Unable to fetch loot data. The API might be offline.```"
            )
            return

        if not api_response.success:
            await self.response.send(
                "```The API returned an unsuccessful response. Please try again later.```"
            )
            return

        stats = api_response.data

        header = discord.Embed(
            title="Prototype & Exotic Tracker — Searchable Items",
            description=(
                "Search by partial name, dash-key, or full name in brackets:\n"
                "```"
                "Partial name — matches any item containing this word:\n"
                "/dth proto stats electrique\n"
                "/dth proto stats walker\n"
                "Full name with special characters — wrap in brackets:\n"
                "/dth proto stats [walker, harris & co]\n"
                "Dash-key — item name lowercased, spaces replaced with dashes:\n"
                "/dth proto stats concentrated-company\n"
                "/dth proto stats gear-mods\n"
                "/dth proto stats shotgun"
                "```"
            ),
            color=discord.Color.blue(),
        )
        header.set_footer(text=f"ISAC v2 • {stats.total_days} days tracked • ProtoTrack")
        await self.response.send(header)

        categories = [
            ("Brand Sets", "Brand Set"),
            ("Gear Sets",  "Gear Set"),
            ("Weapons",    "Weapon"),
            ("Gear Slots", "Gear"),
        ]
        for field_title, cat_key in categories:
            items = sorted(
                [x for x in stats.loot if x.category == cat_key],
                key=lambda x: x.loot.lower(),
            )
            if not items:
                continue

            # Split into fields respecting the 1024-char limit
            chunk_lines = []
            chunk_idx = 1
            embed = discord.Embed(title=field_title, color=discord.Color.gold())

            for item in items:
                line = item.loot
                prospective = "\n".join(chunk_lines + [line])
                if len("```\n" + prospective + "\n```") > 1000 and chunk_lines:
                    label = field_title if chunk_idx == 1 else f"{field_title} (cont.)"
                    embed.add_field(
                        name=label,
                        value="```\n" + "\n".join(chunk_lines) + "\n```",
                        inline=False,
                    )
                    chunk_lines = []
                    chunk_idx += 1
                chunk_lines.append(line)

            if chunk_lines:
                label = field_title if chunk_idx == 1 else f"{field_title} (cont.)"
                embed.add_field(
                    name=label,
                    value="```\n" + "\n".join(chunk_lines) + "\n```",
                    inline=False,
                )

            embed.set_footer(text=f"{len(items)} items")
            await self.response.send(embed)

        # Caches in one final embed
        caches_embed = discord.Embed(title="Vendor Caches", color=discord.Color.gold())
        weapon_names = sorted(
            [x.loot for x in stats.vendor_caches.weapon_caches]
        )
        gear_names = sorted(
            [x.loot for x in stats.vendor_caches.gear_caches]
        )
        caches_embed.add_field(
            name="Weapon Caches",
            value="```\n" + "\n".join(weapon_names) + "\n```",
            inline=True,
        )
        caches_embed.add_field(
            name="Gear Caches",
            value="```\n" + "\n".join(gear_names) + "\n```",
            inline=True,
        )
        caches_embed.set_footer(text="ISAC v2 • ProtoTrack")
        await self.response.send(caches_embed)

    # ── Statistics ────────────────────────────────────────────────────────────

    async def _handle_stats(self, key: Optional[str] = None) -> None:
        try:
            tracker = ProtoTrack()
            api_response = tracker.get_stats()
        except requests.exceptions.RequestException:
            await self.response.send(
                "```Unable to fetch statistics data. The API might be offline.```"
            )
            return

        if not api_response.success:
            await self.response.send(
                "```The API returned an unsuccessful response. Please try again later.```"
            )
            return

        stats = api_response.data

        # Build hashmaps: api_key → LootSummary
        all_items = (
            stats.loot
            + stats.vendor_caches.weapon_caches
            + stats.vendor_caches.gear_caches
        )
        loot_map: Dict[str, object] = {item.key: item for item in all_items}

        if key:
            # Bracket support: if any raw arg contains "[", restore underscores to spaces
            encapsulated = any("[" in arg for arg in (self.args or []))
            if encapsulated:
                key = key.replace("_", " ")

            # 1. Exact key match — strip everything non-alphanumeric, same as API
            lookup = re.sub(r"[^a-z0-9]", "", key.lower())
            item = loot_map.get(lookup)

            # 2. Partial loot-name match
            if not item:
                needle = key.lower().strip()
                matches = [i for i in all_items if needle in i.loot.lower()]
                if len(matches) == 1:
                    item = matches[0]
                elif len(matches) > 1:
                    names = "\n".join(f"  {i.loot}" for i in matches)
                    await self.response.send(
                        f"```Multiple matches for '{key}':\n{names}\n\n"
                        f"Be more specific or use the full name in brackets,\n"
                        f"e.g. /dth proto stats [walker, harris & co]```"
                    )
                    return

            if not item:
                await self.response.send(
                    f"```No loot entry found for '{key}'.\n"
                    f"Run /dth proto stats help to see all searchable items.```"
                )
                return

            await self.response.send(_stats_detail_embed(item, stats))
        else:
            await self.response.send(_stats_overview_embed(stats))


def _stats_overview_embed(stats) -> discord.Embed:
    embed = discord.Embed(
        title="Prototype & Exotic Tracker — Statistics",
        description=(
            f"```"
            f"Days Tracked : {stats.total_days}\n"
            f"Archive      : {stats.first_date or 'N/A'} → {stats.last_date or 'N/A'}\n"
            f"Use /dth proto stats <name> for full item details.\n"
            f"Search by partial or full item name (e.g. walker, concentrated company)\n"
            f"```"
        ),
        color=discord.Color.gold(),
    )

    def _sorted(items):
        return sorted(items, key=lambda x: x.appearances, reverse=True)

    def _block(items, limit=None):
        top = _sorted(items)[:limit] if limit else _sorted(items)
        lines = [f"{i.loot} — {i.appearances}×" for i in top]
        total = len(items)
        shown = len(top)
        if shown < total:
            lines.append(f"[+{total - shown} more — use stats <key>]")
        return "```\n" + "\n".join(lines) + "\n```"

    brand_sets = [x for x in stats.loot if x.category == "Brand Set"]
    gear_sets  = [x for x in stats.loot if x.category == "Gear Set"]
    weapons    = [x for x in stats.loot if x.category == "Weapon"]
    gear_slots = [x for x in stats.loot if x.category == "Gear"]

    embed.add_field(
        name=f"Brand Sets ({len(brand_sets)} total)",
        value=_block(brand_sets, limit=8),
        inline=False,
    )
    embed.add_field(
        name=f"Gear Sets ({len(gear_sets)} total)",
        value=_block(gear_sets, limit=8),
        inline=False,
    )
    embed.add_field(
        name=f"Weapons",
        value=_block(weapons),
        inline=True,
    )
    embed.add_field(
        name=f"Gear Slots",
        value=_block(gear_slots),
        inline=True,
    )
    embed.add_field(
        name="Weapon Caches",
        value=_block(stats.vendor_caches.weapon_caches),
        inline=True,
    )
    embed.add_field(
        name="Gear Caches",
        value=_block(stats.vendor_caches.gear_caches),
        inline=True,
    )

    embed.set_footer(text="ISAC v2 • Powered by ProtoTrack")
    return embed


def _stats_detail_embed(item, stats) -> discord.Embed:
    embed = discord.Embed(
        title=item.loot,
        description=f"```Category  : {item.category}```",
        color=discord.Color.gold(),
    )

    info = (
        "```\n"
        f"Appearances : {item.appearances}\n"
        f"Days Seen   : {item.days_seen}\n"
        f"First Seen  : {item.first_seen}\n"
        f"Last Seen   : {item.last_seen}\n"
        f"Avg Gap     : {item.average_gap_days} days\n"
        "```"
    )
    embed.add_field(name="Statistics", value=info, inline=False)

    if item.top_mission:
        m = item.top_mission
        top = (
            "```\n"
            f"Mission     : {m.name} ({m.short})\n"
            f"Appearances : {m.appearances}×\n"
            f"Last Seen   : {m.last_seen}\n"
            "```"
        )
        embed.add_field(name="Top Mission", value=top, inline=False)

    if item.recent_appearances:
        lines = []
        for occ in item.recent_appearances:
            mission = f"  {occ.mission_name} ({occ.mission_short})" if occ.mission_name else ""
            lines.append(f"{occ.date}{mission}")
        embed.add_field(
            name="Recent Appearances",
            value="```\n" + "\n".join(lines) + "\n```",
            inline=False,
        )

    embed.set_footer(text=f"ISAC v2 • ProtoTrack • {stats.total_days} days tracked")
    return embed
