from datetime import datetime
from typing import List, Optional, Dict, Any


class GuildDto:
    def __init__(
        self,
        discord_server_id: int,
        name: str,
        member_count: int,
        owner_id: Optional[int],
        owner_name: Optional[str],
        created_at: datetime,
        age_days: int,
        icon_url: Optional[str],
        description: Optional[str],
        premium_tier: Optional[str],
        boost_count: int,
        features: List[str],
        verification_level: Optional[str],
    ):
        self._discord_server_id = discord_server_id
        self._name = name
        self._member_count = member_count
        self._owner_id = owner_id
        self._owner_name = owner_name
        self._created_at = created_at
        self._age_days = age_days
        self._icon_url = icon_url
        self._description = description
        self._premium_tier = premium_tier
        self._boost_count = boost_count
        self._features = features
        self._verification_level = verification_level

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "GuildDto":
        return cls(
            discord_server_id=data["discord_server_id"],
            name=data["name"],
            member_count=data["member_count"],
            owner_id=data.get("owner_id"),
            owner_name=data.get("owner_name"),
            created_at=data["created_at"],
            age_days=data["age_days"],
            icon_url=data.get("icon_url"),
            description=data.get("description"),
            premium_tier=data.get("premium_tier"),
            boost_count=data["boost_count"],
            features=data.get("features", []),
            verification_level=data.get("verification_level"),
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "discord_server_id": self._discord_server_id,
            "name": self._name,
            "member_count": self._member_count,
            "owner_id": self._owner_id,
            "owner_name": self._owner_name,
            "created_at": self._created_at,
            "age_days": self._age_days,
            "icon_url": self._icon_url,
            "description": self._description,
            "premium_tier": self._premium_tier,
            "boost_count": self._boost_count,
            "features": self._features,
            "verification_level": self._verification_level,
        }

    # ——— Getters ———

    @property
    def discord_server_id(self) -> int:
        return self._discord_server_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def member_count(self) -> int:
        return self._member_count

    @property
    def owner_id(self) -> Optional[int]:
        return self._owner_id

    @property
    def owner_name(self) -> Optional[str]:
        return self._owner_name

    @property
    def created_at(self) -> datetime:
        return self._created_at

    @property
    def age_days(self) -> int:
        return self._age_days

    @property
    def icon_url(self) -> Optional[str]:
        return self._icon_url

    @property
    def description(self) -> Optional[str]:
        return self._description

    @property
    def premium_tier(self) -> Optional[str]:
        return self._premium_tier

    @property
    def boost_count(self) -> int:
        return self._boost_count

    @property
    def features(self) -> List[str]:
        return self._features

    @property
    def verification_level(self) -> Optional[str]:
        return self._verification_level

    # ——— Setters ———

    @name.setter
    def name(self, new_name: str):
        if not new_name:
            raise ValueError("Guild name cannot be empty")
        self._name = new_name

    @member_count.setter
    def member_count(self, new_count: int):
        if new_count < 0:
            raise ValueError("Member count cannot be negative")
        self._member_count = new_count

    @owner_id.setter
    def owner_id(self, new_id: Optional[int]):
        self._owner_id = new_id

    @owner_name.setter
    def owner_name(self, new_owner_name: Optional[str]):
        self._owner_name = new_owner_name

    @description.setter
    def description(self, new_desc: Optional[str]):
        self._description = new_desc

    @premium_tier.setter
    def premium_tier(self, new_tier: Optional[str]):
        self._premium_tier = new_tier

    @boost_count.setter
    def boost_count(self, new_boosts: int):
        if new_boosts < 0:
            raise ValueError("Boost count cannot be negative")
        self._boost_count = new_boosts

    @features.setter
    def features(self, new_features: List[str]):
        self._features = new_features

    @verification_level.setter
    def verification_level(self, new_level: Optional[str]):
        self._verification_level = new_level
