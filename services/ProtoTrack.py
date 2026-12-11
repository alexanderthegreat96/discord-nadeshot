from dataclasses import dataclass
from typing import List, Optional
from core.Config import Config
import requests

@dataclass
class Mission:
    name: str
    short: str
    loot: str
    category: str
    priority_target_loot: bool

    @classmethod
    def from_dict(cls, data: dict) -> "Mission":
        return cls(
            name=data.get("name", ""),
            short=data.get("short", ""),
            loot=data.get("loot", ""),
            category=data.get("category", ""),
            priority_target_loot=data.get("priority_target_loot", False),
        )


@dataclass
class VendorCaches:
    weapon_caches: List[str]
    gear_caches: List[str]

    @classmethod
    def from_dict(cls, data: dict) -> "VendorCaches":
        return cls(
            weapon_caches=data.get("weapon_caches", []),
            gear_caches=data.get("gear_caches", []),
        )


@dataclass
class TargetLootData:
    date: str
    updated_at: str
    rotation_label: str
    missions: List[Mission]
    vendor_caches: VendorCaches

    @classmethod
    def from_dict(cls, data: dict) -> "TargetLootData":
        return cls(
            date=data.get("date", ""),
            updated_at=data.get("updated_at", ""),
            rotation_label=data.get("rotation_label", ""),
            missions=[Mission.from_dict(m) for m in data.get("missions", [])],
            vendor_caches=VendorCaches.from_dict(data.get("vendor_caches", {})),
        )


@dataclass
class ProtoTrackResponse:
    success: bool
    api_version: int
    data: TargetLootData

    @classmethod
    def from_dict(cls, data: dict) -> "ProtoTrackResponse":
        return cls(
            success=data.get("success", False),
            api_version=data.get("api_version", 1),
            data=TargetLootData.from_dict(data.get("data", {})),
        )


@dataclass
class HistoryData:
    total_days: int
    first_date: Optional[str]
    last_date: Optional[str]
    rotations: List[TargetLootData]

    @classmethod
    def from_dict(cls, data: dict) -> "HistoryData":
        return cls(
            total_days=data.get("total_days", 0),
            first_date=data.get("first_date"),
            last_date=data.get("last_date"),
            rotations=[TargetLootData.from_dict(r) for r in data.get("rotations", [])],
        )


@dataclass
class ProtoTrackHistoryResponse:
    success: bool
    api_version: int
    data: HistoryData

    @classmethod
    def from_dict(cls, data: dict) -> "ProtoTrackHistoryResponse":
        return cls(
            success=data.get("success", False),
            api_version=data.get("api_version", 1),
            data=HistoryData.from_dict(data.get("data", {})),
        )


# ── Statistics ────────────────────────────────────────────────────────────────

@dataclass
class TopMission:
    name: str
    short: str
    appearances: int
    last_seen: str

    @classmethod
    def from_dict(cls, data: dict) -> "TopMission":
        return cls(
            name=data.get("name", ""),
            short=data.get("short", ""),
            appearances=data.get("appearances", 0),
            last_seen=data.get("last_seen", ""),
        )


@dataclass
class Occurrence:
    date: str
    loot: str
    category: str
    mission_name: str
    mission_short: str

    @classmethod
    def from_dict(cls, data: dict) -> "Occurrence":
        return cls(
            date=data.get("date", ""),
            loot=data.get("loot", ""),
            category=data.get("category", ""),
            mission_name=data.get("mission_name", ""),
            mission_short=data.get("mission_short", ""),
        )


@dataclass
class LootSummary:
    key: str
    loot: str
    category: str
    appearances: int
    days_seen: int
    first_seen: str
    last_seen: str
    average_gap_days: int
    top_mission: Optional[TopMission]
    recent_appearances: List[Occurrence]

    @classmethod
    def from_dict(cls, data: dict) -> "LootSummary":
        raw_top = data.get("top_mission")
        return cls(
            key=data.get("key", ""),
            loot=data.get("loot", ""),
            category=data.get("category", ""),
            appearances=data.get("appearances", 0),
            days_seen=data.get("days_seen", 0),
            first_seen=data.get("first_seen", ""),
            last_seen=data.get("last_seen", ""),
            average_gap_days=data.get("average_gap_days", 0),
            top_mission=TopMission.from_dict(raw_top) if raw_top else None,
            recent_appearances=[
                Occurrence.from_dict(o) for o in data.get("recent_appearances", [])
            ],
        )


@dataclass
class StatsVendorCaches:
    weapon_caches: List[LootSummary]
    gear_caches: List[LootSummary]

    @classmethod
    def from_dict(cls, data: dict) -> "StatsVendorCaches":
        return cls(
            weapon_caches=[LootSummary.from_dict(x) for x in data.get("weapon_caches", [])],
            gear_caches=[LootSummary.from_dict(x) for x in data.get("gear_caches", [])],
        )


@dataclass
class StatsData:
    total_days: int
    first_date: Optional[str]
    last_date: Optional[str]
    loot: List[LootSummary]
    vendor_caches: StatsVendorCaches

    @classmethod
    def from_dict(cls, data: dict) -> "StatsData":
        return cls(
            total_days=data.get("total_days", 0),
            first_date=data.get("first_date"),
            last_date=data.get("last_date"),
            loot=[LootSummary.from_dict(x) for x in data.get("loot", [])],
            vendor_caches=StatsVendorCaches.from_dict(data.get("vendor_caches", {})),
        )


@dataclass
class ProtoTrackStatsResponse:
    success: bool
    api_version: int
    data: StatsData

    @classmethod
    def from_dict(cls, data: dict) -> "ProtoTrackStatsResponse":
        return cls(
            success=data.get("success", False),
            api_version=data.get("api_version", 1),
            data=StatsData.from_dict(data.get("data", {})),
        )


# service data
class ProtoTrack:
    def __init__(self) -> None:
        self.config: Config = Config()
        self.api_url : str = self.config.env().get("PROTOTRACK_API_URL", "str", "https://prototrack.gg/api/target-loot.php")
        self.api_key : str = self.config.env().get("PROTOTRACK_API_KEY", "str", "some-api-key")

        self.headers : dict[str, str] =  {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
    
    def get_data(self) -> ProtoTrackResponse:
        response = requests.get(self.api_url, headers=self.headers, timeout=15)
        response.raise_for_status()
        return ProtoTrackResponse.from_dict(response.json())

    def get_data_by_date(self, date: str) -> ProtoTrackResponse:
        response = requests.get(self.api_url, headers=self.headers, params={"date": date}, timeout=15)
        # 404 returns a valid JSON error body — don't raise, let success=False surface it
        if response.status_code not in (200, 404):
            response.raise_for_status()
        return ProtoTrackResponse.from_dict(response.json())

    def get_history(self) -> ProtoTrackHistoryResponse:
        response = requests.get(self.api_url, headers=self.headers, params={"history": "all"}, timeout=30)
        response.raise_for_status()
        return ProtoTrackHistoryResponse.from_dict(response.json())

    def get_stats(self) -> ProtoTrackStatsResponse:
        response = requests.get(self.api_url, headers=self.headers, params={"history": "stats"}, timeout=30)
        response.raise_for_status()
        return ProtoTrackStatsResponse.from_dict(response.json())
