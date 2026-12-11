from datetime import datetime
from typing import Optional, Dict, Any


class ChannelDto:
    def __init__(
        self,
        discord_channel_id: int,
        name: str,
        type: str,
        guild_id: int,
        guild_name: str,
        position: int,
        category_id: Optional[int],
        category_name: Optional[str],
        topic: Optional[str],
        is_nsfw: bool,
        created_at: datetime,
    ):
        self._discord_channel_id = discord_channel_id
        self._name = name
        self._type = type
        self._guild_id = guild_id
        self._guild_name = guild_name
        self._position = position
        self._category_id = category_id
        self._category_name = category_name
        self._topic = topic
        self._is_nsfw = is_nsfw
        self._created_at = created_at

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ChannelDto":
        return cls(
            discord_channel_id=data["discord_channel_id"],
            name=data["name"],
            type=data["type"],
            guild_id=data["guild_id"],
            guild_name=data["guild_name"],
            position=data["position"],
            category_id=data.get("category_id"),
            category_name=data.get("category_name"),
            topic=data.get("topic"),
            is_nsfw=data["is_nsfw"],
            created_at=data["created_at"],
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "discord_channel_id": self._discord_channel_id,
            "name": self._name,
            "type": self._type,
            "guild_id": self._guild_id,
            "guild_name": self._guild_name,
            "position": self._position,
            "category_id": self._category_id,
            "category_name": self._category_name,
            "topic": self._topic,
            "is_nsfw": self._is_nsfw,
            "created_at": self._created_at,
        }

    # ——— Getters ———

    @property
    def channel_id(self) -> int:
        return self._discord_channel_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def type(self) -> str:
        return self._type

    @property
    def guild_id(self) -> int:
        return self._guild_id

    @property
    def guild_name(self) -> str:
        return self._guild_name

    @property
    def position(self) -> int:
        return self._position

    @property
    def category_id(self) -> Optional[int]:
        return self._category_id

    @property
    def category_name(self) -> Optional[str]:
        return self._category_name

    @property
    def topic(self) -> Optional[str]:
        return self._topic

    @property
    def is_nsfw(self) -> bool:
        return self._is_nsfw

    @property
    def created_at(self) -> datetime:
        return self._created_at

    # ——— Setters ———

    @name.setter
    def name(self, new_name: str):
        if not new_name:
            raise ValueError("Channel name cannot be empty")
        self._name = new_name

    @position.setter
    def position(self, new_position: int):
        if new_position < 0:
            raise ValueError("Position must be non-negative")
        self._position = new_position

    @category_id.setter
    def category_id(self, new_id: Optional[int]):
        self._category_id = new_id

    @category_name.setter
    def category_name(self, new_name: Optional[str]):
        self._category_name = new_name

    @topic.setter
    def topic(self, new_topic: Optional[str]):
        self._topic = new_topic

    @is_nsfw.setter
    def is_nsfw(self, flag: bool):
        self._is_nsfw = flag
