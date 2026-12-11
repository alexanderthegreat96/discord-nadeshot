from datetime import datetime
from typing import Dict, Any, Optional


class MessageDto:
    def __init__(
        self,
        discord_message_id: int,
        content: str,
        channel_name: str,
        channel_id: int,
        author_id: int,
        author_name: str,
        global_name: Optional[str],
        author_is_bot: bool,
        guild_name: str,
        guild_id: int,
        message_type: str,
        message_flags: str,
        created_at: int,
        event: str,
    ):
        self._discord_message_id = discord_message_id
        self._content = content
        self._channel_name = channel_name
        self._channel_id = channel_id
        self._author_id = author_id
        self._author_name = author_name
        self._global_name = global_name
        self._author_is_bot = author_is_bot
        self._guild_name = guild_name
        self._guild_id = guild_id
        self._message_type = message_type
        self._message_flags = message_flags
        self._created_at = created_at
        self._event = event

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MessageDto":
        return cls(
            discord_message_id=data["discord_message_id"],
            content=data["content"],
            channel_name=data["channel_name"],
            channel_id=data["channel_id"],
            author_id=data["author_id"],
            author_name=data["author_name"],
            global_name=data.get("global_name"),
            author_is_bot=data["author_is_bot"],
            guild_name=data["guild_name"],
            guild_id=data["guild_id"],
            message_type=data["message_type"],
            message_flags=data["message_flags"],
            created_at=data["created_at"],
            event=data["event"],
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "discord_message_id": self._discord_message_id,
            "content": self._content,
            "channel_name": self._channel_name,
            "channel_id": self._channel_id,
            "author_id": self._author_id,
            "author_name": self._author_name,
            "global_name": self._global_name,
            "author_is_bot": self._author_is_bot,
            "guild_name": self._guild_name,
            "guild_id": self._guild_id,
            "message_type": self._message_type,
            "message_flags": self._message_flags,
            "created_at": self._created_at,
            "event": self._event,
        }

    # ——— Getters ———

    @property
    def message_id(self) -> int:
        return self._discord_message_id

    @property
    def content(self) -> str:
        return self._content

    @property
    def channel_name(self) -> str:
        return self._channel_name

    @property
    def channel_id(self) -> int:
        return self._channel_id

    @property
    def author_id(self) -> int:
        return self._author_id

    @property
    def author_name(self) -> str:
        return self._author_name

    @property
    def global_name(self) -> Optional[str]:
        return self._global_name

    @property
    def author_is_bot(self) -> bool:
        return self._author_is_bot

    @property
    def guild_name(self) -> str:
        return self._guild_name

    @property
    def guild_id(self) -> int:
        return self._guild_id

    @property
    def message_type(self) -> str:
        return self._message_type

    @property
    def message_flags(self) -> str:
        return self._message_flags

    @property
    def created_at(self) -> int:
        return self._created_at

    @property
    def event(self) -> str:
        return self._event

    # ——— Setters ———

    @content.setter
    def content(self, new_content: str):
        if new_content is None:
            raise ValueError("Content cannot be None")
        self._content = new_content

    @event.setter
    def event(self, new_event: str):
        if new_event not in ("create", "update", "delete"):
            raise ValueError("Event must be 'create', 'update', or 'delete'")
        self._event = new_event

    @message_flags.setter
    def message_flags(self, new_flags: str):
        self._message_flags = new_flags

    @message_type.setter
    def message_type(self, new_type: str):
        self._message_type = new_type
