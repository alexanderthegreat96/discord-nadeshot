from typing import Union

from mongo_api_client.MongoApiClient import MongoApiResponse

from core.Config import Config
from services.Mongo import Mongo


class MongoLogger:
    """
    A basic logger that writes log entries to a MongoDB collection.
    """

    def __init__(self):
        self.config = Config()
        self.mongo = Mongo()

        # Read DB and collection names from environment or use defaults
        self.db_name = self.config.env().get(
            "MONGO_LOGGING_DB", "string", "isac_v2_logging"
        )
        self.collection_name = self.config.env().get(
            "MONGO_LOGGING_COLLECTION", "string", "bot_logs"
        )

    def log(self, data: Union[str, dict, list]) -> MongoApiResponse:
        """
        Inserts a single log entry into the configured MongoDB collection.
        :param data: The log data to insert. Can be a string or a dict.
        :return: The result of the MongoDB insert operation.
        """
        # If data is just a string, you could wrap it in a dict
        # for a more uniform structure:
        if isinstance(data, str):
            data = {"message": data}

        result = (
            self.mongo.get_client()
            .into_db(self.db_name)
            .into_table(self.collection_name)
            .insert(data)
        )

        return result
