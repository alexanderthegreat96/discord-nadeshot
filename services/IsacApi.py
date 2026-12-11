from __future__ import annotations
import requests
from core.EnvParser import *
from from_root import from_root
from typing import Optional, Any, Dict, List
from urllib.parse import urlencode


def http_build_query(data: Dict[str, Any]) -> str:
    """
    Build a URL-encoded query string from a dictionary, removing empty elements.

    :param data: Dictionary containing query parameters.
    :return: URL-encoded query string.
    """
    if not isinstance(data, dict):
        raise TypeError("Input must be a dictionary")

    # Remove empty elements from the dictionary
    filtered_data = {k: v for k, v in data.items() if v not in ("", None, [], {}, ())}

    # Build and return the query string
    return urlencode(filtered_data)


class IsacApiWrapper:
    def __init__(
        self, 
        api_url: Optional[str] = None, 
        api_key: Optional[str] = None, 
        platform: str = "uplay"
    ) -> None:
        env = EnvParser(from_root(".env"))
        
        self.api_url: str = (
            api_url if api_url else env.get("ISAC_API_URL", "str", "http://localhost:9876")
        )
        self.api_key: str = (
            api_key if api_key else env.get("ISAC_API_KEY", "str", "random-api-key-blah")
        )
        self.platform: str = platform

    def __make_request(
        self,
        request_type: str = "GET",
        endpoint: str = "",
        data: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        form_encoded: bool = False,
        timeout: Optional[float] = None,
    ) -> Dict[str, Any]:
        """
        Makes an HTTP request to the ISAC Division 2 API.
        """
        if not headers:
            headers = {}

        # always include your API key
        headers["isac-api-key"] = self.api_key
        headers["Accept"] = "application/json"

        # choose content type based on form_encoded flag
        if form_encoded:
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        else:
            headers["Content-Type"] = "application/json"

        try:
            url = f"{self.api_url}/{endpoint}"

            # dispatch the request
            if request_type == "GET":
                response = requests.get(
                    url, headers=headers, params=data, timeout=timeout
                )

            elif request_type in ("POST", "PATCH"):
                if form_encoded:
                    body = urlencode(data or {})
                    send_kwargs: Dict[str, Any] = {"data": body}
                else:
                    send_kwargs = {"json": data}

                if request_type == "POST":
                    response = requests.post(
                        url, headers=headers, timeout=timeout, **send_kwargs
                    )
                else:  # PATCH
                    response = requests.patch(
                        url, headers=headers, timeout=timeout, **send_kwargs
                    )

            elif request_type == "DELETE":
                response = requests.delete(url, headers=headers, timeout=timeout)

            else:
                raise ValueError(f"Invalid request type: {request_type}")

            # make sure we got back valid JSON
            try:
                return response.json()
            except ValueError:
                return {
                    "status": False,
                    "error": "API did not return valid JSON.",
                }

        except requests.exceptions.RequestException:
            return {
                "status": False,
                "code": 500,
                "error": "There was an error contacting the API.",
            }

    def set_platform(self, platform: str) -> IsacApiWrapper:
        self.platform = platform
        return self

    def track_by_username(
        self,
        username: str = "randomname123",
        force_pull: bool = False,
        reverse_search: bool = True,
    ) -> Dict[str, Any]:
        query_str: Dict[str, str] = {
            "force": "true" if force_pull else "false",
            "reverse_search": "false" if not reverse_search else "true",
        }

        return self.__make_request(
            request_type="GET",
            endpoint=f"query/{self.platform}/by-username/{username}?{http_build_query(query_str)}",
        )

    def track_by_identifier(
        self,
        identifier: str = "random-identifier-123",
        force_pull: bool = False,
        reverse_search: bool = True,
    ) -> Dict[str, Any]:
        query_str: Dict[str, str] = {
            "force": "true" if force_pull else "false",
            "reverse_search": "false" if not reverse_search else "true",
        }

        return self.__make_request(
            request_type="GET",
            endpoint=f"query/{self.platform}/by-uid/{identifier}?{http_build_query(query_str)}",
        )

    def fetch_latest_username(self, identifier: str = "random-identifier-123") -> Dict[str, Any]:
        return self.__make_request(
            request_type="GET",
            endpoint=f"query/{self.platform}/get-username/{identifier}",
        )

    def list_players(
        self,
        username: Optional[str] = None,
        identifier: Optional[str] = None,
        nickname: Optional[str] = None,
        is_cheater: bool = False,
        is_boosted: bool = False,
        is_cheater_companion: bool = False,
        page: int = 1,
        per_page: int = 20,
        order_by: str = "created_at",
        order_by_direction: str = "DESC",
    ) -> Dict[str, Any]:
        request_params: Dict[str, Any] = {
            "username": username,
            "identifier": identifier,
            "nickname": nickname,
            "isCheater": "true" if is_cheater else "false",
            "isBoosted": "true" if is_boosted else "false",
            "isCheaterCompanion": "true" if is_cheater_companion else "false",
            "page": page,
            "perPage": per_page,
            "orderBy": order_by,
            "orderByDirection": order_by_direction,
        }

        return self.__make_request(
            request_type="GET",
            endpoint=f"players/{self.platform}/list?{http_build_query(request_params)}",
        )

    def search_players(self, keywords: Optional[str] = None, global_search: bool = True) -> Dict[str, Any]:
        query_str: Dict[str, str] = {
            "keywords": keywords or "",
            "global_search": "true" if global_search else "false",
        }
        return self.__make_request(
            request_type="GET",
            endpoint=f"search/{self.platform}?{http_build_query(query_str)}",
        )

    def search_usernames(self, keywords: Optional[str] = None) -> Dict[str, Any]:
        query_str: Dict[str, str] = {"keywords": keywords or ""}

        return self.__make_request(
            request_type="GET",
            endpoint=f"username-search/{self.platform}?{http_build_query(query_str)}",
        )

    def analyze(self, identifier: str) -> Dict[str, Any]:
        return self.__make_request(
            request_type="GET", endpoint=f"analyze/{self.platform}/{identifier}"
        )

    def apply_boosted_account_mark(self, identifier: str) -> Dict[str, Any]:
        return self.__make_request(
            request_type="POST",
            endpoint=f"boosted-accounts/{self.platform}/{identifier}",
        )

    def remove_boosted_account_mark(self, identifier: str) -> Dict[str, Any]:
        return self.__make_request(
            request_type="DELETE",
            endpoint=f"boosted-accounts/{self.platform}/{identifier}",
        )

    def apply_cheater_companion_mark(self, identifier: str) -> Dict[str, Any]:
        return self.__make_request(
            request_type="POST",
            endpoint=f"cheater-companion/{self.platform}/{identifier}",
        )

    def remove_cheater_companion_mark(self, identifier: str) -> Dict[str, Any]:
        return self.__make_request(
            request_type="DELETE",
            endpoint=f"cheater-companion/{self.platform}/{identifier}",
        )

    def set_nickname(
        self, identifier: str, author: str, nickname: str
    ) -> Dict[str, Any]:
        if not author or not identifier or not nickname:
            return {
                "status": False,
                "error": "Author, Identifier and Nickname are mandatory",
            }

        data: Dict[str, str] = {"author": author, "nickname": nickname}

        # FIXED: Removed 'self' as an argument and corrected 'type' to 'request_type'
        return self.__make_request(
            request_type="POST",
            endpoint=f"nickname/{self.platform}/{identifier}",
            data=data,
        )

    def remove_nickname(self, identifier: str) -> Dict[str, Any]:
        return self.__make_request(
            request_type="DELETE", endpoint=f"nickname/{self.platform}/{identifier}"
        )

    def retrieve_stats(self) -> Dict[str, Any]:
        return self.__make_request(request_type="GET", endpoint="stats")

    def retrieve_merits(self) -> Dict[str, Any]:
        return self.__make_request(request_type="GET", endpoint="user-merits")

    def retrieve_custom_merits(self) -> Dict[str, Any]:
        return self.__make_request(
            request_type="GET", endpoint=f"custom-merits/{self.platform}"
        )

    def get_by_identifier(
        self,
        identifier: str = "random-identifier-123",
    ) -> Dict[str, Any]:
        return self.__make_request(
            request_type="GET",
            endpoint=f"players/{self.platform}/by-identifier/{identifier}",
        )

    def get_multiple_by_identifiers(
        self, identifiers: Optional[List[str]] = None, ids: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        # FIXED: Avoid mutable default arguments like [] in the method signature.
        return self.__make_request(
            request_type="POST",
            endpoint=f"players/{self.platform}/by-ids",
            data={"identifiers": identifiers or [], "ids": ids or []},
        )

    def report_player(self, identifier: str = "random-identifier") -> Dict[str, Any]:
        return self.__make_request(
            request_type="GET", endpoint=f"ubisoft-report/{self.platform}/{identifier}"
        )

    def anti_cheat(
        self,
        time_played: int,
        weapon_hits: int,
        headshots: int,
        bodyshots: int,
        headshot_kills: int,
        npc_kills: int,
        critical_hits: int,
    ) -> Dict[str, Any]:
        data: Dict[str, int] = {
            "timePlayed": time_played,
            "weaponHits": weapon_hits,
            "headshots": headshots,
            "bodyshots": bodyshots,
            "headshotKills": headshot_kills,
            "npcKills": npc_kills,
            "criticalHits": critical_hits
        }

        return self.__make_request(
            request_type="POST", endpoint="anti-cheat/", data=data, form_encoded=True
        )