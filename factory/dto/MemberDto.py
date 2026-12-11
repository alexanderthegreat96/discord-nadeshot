from datetime import datetime
from typing import List, Optional, Dict, Any


class MemberDto:
    def __init__(
        self,
        discord_user_id: int,
        username: str,
        global_name: Optional[str],
        discriminator: str,
        full_username: str,
        is_bot: bool,
        display_name: str,
        mention: str,
        created_at: datetime,
        age_in_days: int,
        joined_at: datetime,
        nickname: Optional[str],
        pending: bool,
        premium_since: Optional[datetime],
        public_flags: List[str],
        roles: List[str],
        top_role: str,
        status: str,
        activity: Optional[str],
        boosting_since: Optional[datetime],
        mobile_status: str,
        desktop_status: str,
        web_status: str,
        guild_id: int,
        guild_name: str,
        avatar_url: str,
        banner_url: Optional[str],
        default_avatar_url: str,
        guild_avatar_url: Optional[str],
        accent_color: Optional[str],
    ):
        self._discord_user_id = discord_user_id
        self._username = username
        self._global_name = global_name
        self._discriminator = discriminator
        self._full_username = full_username
        self._is_bot = is_bot
        self._display_name = display_name
        self._mention = mention
        self._created_at = created_at
        self._age_in_days = age_in_days
        self._joined_at = joined_at
        self._nickname = nickname
        self._pending = pending
        self._premium_since = premium_since
        self._public_flags = public_flags
        self._roles = roles
        self._top_role = top_role
        self._status = status
        self._activity = activity
        self._boosting_since = boosting_since
        self._mobile_status = mobile_status
        self._desktop_status = desktop_status
        self._web_status = web_status
        self._guild_id = guild_id
        self._guild_name = guild_name
        self._avatar_url = avatar_url
        self._banner_url = banner_url
        self._default_avatar_url = default_avatar_url
        self._guild_avatar_url = guild_avatar_url
        self._accent_color = accent_color

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MemberDto":
        return cls(
            discord_user_id=data["discord_user_id"],
            username=data["username"],
            global_name=data.get("global_name"),
            discriminator=data["discriminator"],
            full_username=data["full_username"],
            is_bot=data["is_bot"],
            display_name=data["display_name"],
            mention=data["mention"],
            created_at=data["created_at"],
            age_in_days=data["age_in_days"],
            joined_at=data["joined_at"],
            nickname=data.get("nickname"),
            pending=data["pending"],
            premium_since=data.get("premium_since"),
            public_flags=data.get("public_flags", []),
            roles=data.get("roles", []),
            top_role=data["top_role"],
            status=data["status"],
            activity=data.get("activity"),
            boosting_since=data.get("boosting_since"),
            mobile_status=data["mobile_status"],
            desktop_status=data["desktop_status"],
            web_status=data["web_status"],
            guild_id=data["guild_id"],
            guild_name=data["guild_name"],
            avatar_url=data["avatar_url"],
            banner_url=data.get("banner_url"),
            default_avatar_url=data["default_avatar_url"],
            guild_avatar_url=data.get("guild_avatar_url"),
            accent_color=data.get("accent_color"),
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "discord_user_id": self._discord_user_id,
            "username": self._username,
            "global_name": self._global_name,
            "discriminator": self._discriminator,
            "full_username": self._full_username,
            "is_bot": self._is_bot,
            "display_name": self._display_name,
            "mention": self._mention,
            "created_at": self._created_at,
            "age_in_days": self._age_in_days,
            "joined_at": self._joined_at,
            "nickname": self._nickname,
            "pending": self._pending,
            "premium_since": self._premium_since,
            "public_flags": self._public_flags,
            "roles": self._roles,
            "top_role": self._top_role,
            "status": self._status,
            "activity": self._activity,
            "boosting_since": self._boosting_since,
            "mobile_status": self._mobile_status,
            "desktop_status": self._desktop_status,
            "web_status": self._web_status,
            "guild_id": self._guild_id,
            "guild_name": self._guild_name,
            "avatar_url": self._avatar_url,
            "banner_url": self._banner_url,
            "default_avatar_url": self._default_avatar_url,
            "guild_avatar_url": self._guild_avatar_url,
            "accent_color": self._accent_color,
        }

    # ——— Getters ———

    @property
    def id(self) -> int:
        return self._discord_user_id

    @property
    def username(self) -> str:
        return self._username

    @property
    def global_name(self) -> Optional[str]:
        return self._global_name

    @property
    def full_username(self) -> str:
        return self._full_username

    @property
    def is_bot(self) -> bool:
        return self._is_bot

    @property
    def display_name(self) -> str:
        return self._display_name

    @property
    def mention(self) -> str:
        return self._mention

    @property
    def created_at(self) -> datetime:
        return self._created_at

    @property
    def joined_at(self) -> datetime:
        return self._joined_at

    @property
    def roles(self) -> List[str]:
        return self._roles

    @property
    def status(self) -> str:
        return self._status

    # …you can add more getters for other fields…

    # ——— Example Setters ———

    @username.setter
    def username(self, new: str):
        if not new:
            raise ValueError("Username cannot be empty")
        self._username = new

    @display_name.setter
    def display_name(self, new: str):
        self._display_name = new

    @roles.setter
    def roles(self, new_roles: List[str]):
        self._roles = new_roles

    @status.setter
    def status(self, new_status: str):
        self._status = new_status
