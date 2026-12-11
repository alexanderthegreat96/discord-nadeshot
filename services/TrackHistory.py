from core.Config import Config
from core.Cache import Cache
from core.Logger import Logger
from utils.helpers import decode_byes_from_redis
from core.EnvParser import is_json
import json


class TrackHistory:
    def __init__(self, discord_user_id: int, platform: str = "uplay"):
        config: Config = Config()
        self.cache: Cache = Cache()
        self.loger: Logger = Logger("TrackHistory").get_logger()

        self.discord_user_id: int = discord_user_id
        self.platform: str = platform
        self.redis_track_history_cache_key = config.env().get(
            "DISCORD_TRACK_HISTORY_CACHE_KEY", "str", "track-history"
        )

        self.full_cache_key: str = f"{self.redis_track_history_cache_key}:{self.platform}:{self.discord_user_id}"

    def get_history(self) -> list:
        # will return the history from cache
        data: dict = self.cache.get_data(self.full_cache_key)
        if not data["status"]:
            return []

        data_raw: str = decode_byes_from_redis(data.get("data"))
        if not is_json(data_raw):
            return []

        return json.loads(data_raw)

    def add_item(self, item: dict) -> dict:
        """
        Adds a new tracking item to the history.

        The expected structure of the item is something like:
        {
            'username': 'username',
            'identifier': '1231j-123-v--123',
            'is_cheater': False,
            'is_boosted': False,
            'is_cheater_companion': False,
            'accounts': [],
            'tracked_at': 'Y-m-d h:i'
        }

        This method:
        - Retrieves the current history (which is stored as a JSON list).
        - Ensures uniqueness by removing any existing entry with the same identifier.
        - Inserts the new item at the beginning.
        - Ensures there are at most 30 unique items.
        - Caches the updated history with a TTL of 72 hours.
        """
        try:
            history = self.get_history()
            # If the stored history is not a list, initialize an empty list.
            if not isinstance(history, list):
                self.loger.warning(
                    "History data is not a list. Reinitializing history."
                )
                history = []
        except Exception as e:
            self.loger.error(f"Error retrieving history: {e}")
            history = []

        # Check that the new item contains an identifier.
        identifier = item.get("identifier")
        if identifier is None:
            self.loger.error("Item must include an 'identifier' field.")
            return {
                "status": False,
                "error": "Item must include an 'identifier' field.",
            }

        # Remove any existing entry with the same identifier.
        history = [
            existing_item
            for existing_item in history
            if existing_item.get("identifier") != identifier
        ]

        # Insert the new item at the beginning.
        history.insert(0, item)

        # Trim the list to at most 30 items.
        if len(history) > 30:
            history = history[:30]

        # Convert the updated history to JSON.
        new_data = json.dumps(history)

        # Store the updated history in the cache with a TTL of 72 hours (259200 seconds).
        try:
            self.cache.set_data(
                key=self.full_cache_key, data=new_data, expiration_in_seconds=259200
            )
        except Exception as e:
            self.loger.error(f"Error setting cache data: {e}")
            return {"status": False, "error": "Failed to update history cache."}

        return {"status": True, "data": item}
