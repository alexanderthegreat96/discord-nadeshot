import discord
from typing import Optional, Union


class ChannelWrapper:
    def __init__(
        self,
        channel: Union[
            discord.TextChannel,
            discord.VoiceChannel,
            discord.StageChannel,
            discord.Thread,
            discord.DMChannel,
            discord.GroupChannel,
            discord.PartialMessageable,
        ],
    ):
        self.channel = channel

    def get_id(self) -> int:
        return getattr(self.channel, "id", 0)

    def get_name(self) -> str:
        return getattr(self.channel, "name", "Unknown")

    def get_type(self) -> str:
        return str(getattr(self.channel, "type", "unknown"))

    def get_guild_id(self) -> Optional[int]:
        return getattr(getattr(self.channel, "guild", None), "id", None)

    def get_guild_name(self) -> Optional[str]:
        return getattr(getattr(self.channel, "guild", None), "name", None)

    def get_position(self) -> Optional[int]:
        return getattr(self.channel, "position", None)

    def get_category_id(self) -> Optional[int]:
        return getattr(self.channel, "category_id", None)

    def get_category_name(self) -> Optional[str]:
        category = getattr(self.channel, "category", None)
        return getattr(category, "name", None) if category else None

    def get_topic(self) -> Optional[str]:
        return getattr(self.channel, "topic", None)

    def is_nsfw(self) -> Optional[bool]:
        nsfw_method = getattr(self.channel, "is_nsfw", None)
        return nsfw_method() if callable(nsfw_method) else None

    def get_created_at(self) -> Optional[str]:
        created_at = getattr(self.channel, "created_at", None)
        return created_at.isoformat() if created_at else None

    def get_channel_info(self) -> dict:
        return {
            "channel_id": str(self.get_id()),
            "name": self.get_name(),
            "type": self.get_type(),
            "guild_id": str(self.get_guild_id()),
            "guild_name": self.get_guild_name(),
            "position": self.get_position(),
            "category_id": str(self.get_category_id()),
            "category_name": self.get_category_name(),
            "topic": self.get_topic(),
            "is_nsfw": self.is_nsfw(),
            "created_at": self.get_created_at(),
        }

    def __str__(self):
        return f"Channel(id={self.get_id()}, name='{self.get_name()}', type='{self.get_type()}')"
