import discord
import datetime
from typing import List


class GuildWrapper:
    def __init__(self, guild: discord.Guild) -> None:
        if guild is None:
            # Handle the case where guild is None (e.g., DM or missing guild context)
            self.guild = None
            self.guild_id = 0
            self.guild_name = "direct_message"
            self.member_count = 0
            self.owner = None
            self.owner_id = 0
            self.created_at = None
            self.icon_url = None
            self.description = None
            self.premium_tier = 0
            self.boost_count = 0
            self.features = []
            self.verification_level = None
        else:
            # Assign guild attributes if a valid guild object is provided
            self.guild = guild
            self.guild_id = guild.id
            self.guild_name = guild.name
            self.member_count = guild.member_count
            # guild.owner needs the member cache (SERVER_MEMBERS intent);
            # owner_id is always sent by Discord.
            self.owner = guild.owner  # discord.Member object or None
            self.owner_id = guild.owner_id or 0
            self.created_at = guild.created_at
            self.icon_url = guild.icon.url if guild.icon else None
            self.description = guild.description
            self.premium_tier = guild.premium_tier
            self.boost_count = guild.premium_subscription_count
            self.features = guild.features
            self.verification_level = guild.verification_level

    def get_guild_id(self) -> int:
        return self.guild_id

    def get_guild_name(self) -> str:
        return self.guild_name

    def get_member_count(self) -> int:
        return self.member_count

    def get_owner(self) -> discord.Member:
        return self.owner

    def get_owner_id(self) -> int:
        """
        Return the owner's ID. Always available: Discord sends it with the
        server, whatever intents the bot has (0 outside a server).
        """
        return self.owner_id

    async def fetch_owner(self) -> discord.Member | None:
        """
        Return the owner as a Member, asking Discord when it isn't cached.

        get_owner() reads the member cache, which stays mostly empty without
        the SERVER_MEMBERS intent. fetch_member works without that intent.
        """
        if self.owner is not None:
            return self.owner
        if self.guild is None or not self.owner_id:
            return None
        try:
            self.owner = await self.guild.fetch_member(self.owner_id)
        except discord.HTTPException:
            return None
        return self.owner

    def get_region(self):
        return self.region

    def get_creation_date(self) -> str:
        return self.created_at.strftime("%Y-%m-%d %H:%M:%S")

    def get_age_in_days(self) -> int:
        today = datetime.datetime.now().date()
        server_creation_date = self.created_at.date()
        return (today - server_creation_date).days

    def get_icon_url(self) -> str:
        return self.icon_url

    def get_description(self) -> str:
        return self.description or "No description available."

    def get_premium_tier(self) -> int:
        return self.premium_tier

    def get_boost_count(self) -> int:
        return self.boost_count

    def get_features(self) -> list:
        return self.features

    def get_verification_level(self) -> discord.VerificationLevel:
        return self.verification_level

    def get_guild_members(self) -> List[discord.Member]:
        return self.guild.members

    def to_dict(self) -> dict:
        return {
            "id": self.guild_id,
            "name": self.guild_name,
            "member_count": self.member_count,
            "owner_id": self.owner_id or None,
            "owner_name": str(self.owner) if self.owner else "Unknown",
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "age_days": self.get_age_in_days() if self.created_at else None,
            "icon_url": self.icon_url,
            "description": self.description or "No description available.",
            "premium_tier": self.premium_tier,
            "boost_count": self.boost_count,
            "features": self.features,
            "verification_level": str(self.verification_level)
            if self.verification_level
            else None,
        }
