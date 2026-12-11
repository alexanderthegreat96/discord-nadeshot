from mongo_api_client import MongoApiClient
from core.Config import Config


class Mongo:
    """A simple wrapper for the MongoDB API client."""

    def __init__(self):
        """
        Initializes the Mongo wrapper class with pre-configured settings.
        """
        config = Config()

        self.mongo_api = MongoApiClient(
            server_url=config.env().get("MONGO_API_HOST", "string", "localhost"),
            server_port=config.env().get("MONGO_API_PORT", "int", 9874),
            scheme=config.env().get("MONGO_API_SCHEME", "string", "http"),
            api_key=config.env().get("MONGO_API_KEY", "string", "asdasdasdasd"),
        )

    def get_client(self) -> MongoApiClient:
        """
        Returns the pre-configured MongoDB API client instance.

        Returns:
            MongoApiClient: The MongoDB API client instance.
        """
        return self.mongo_api
