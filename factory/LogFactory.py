import time
from services.PublishLog import PublishLog
from models.DiscordLog import DiscordLog  # Ensure correct import path
from core.Config import Config
from core.Logger import Logger


class LogFactory:
    LOG_TYPES = {
        "track": "Tracking",
        "me": "Profile-Tracking",
        "search": "Global Search",
        "filtered-search": "Filtered Search",
        "register": "Profile Registration",
        "unregister": "Profile Removal",
        "leave": "Server-Leave",
        "join": "Server-Join",
        "user-ban": "User-Ban",
        "server-ban": "Server-Ban",
        "unban": "User-Unban",
        "add-cheater": "Cheater-Flag",
        "remove-cheater": "Cheater-Unflag",
        "vendors": "Vendors",
        "analyze": "Analyze",
        "compare": "Player Comparison Tool",
    }

    LOG_ACTIONS = {
        "track": "is tracking",
        "me": "checking their profile",
        "search": "is performing a search",
        "register": "is trying to register",
        "unregister": "is trying to delete their profile",
        "join": "is joining",
        "leave": "is leaving",
        "user-ban": "just got banned",
        "server-ban": "just got banned",
        "unban": "is getting unbanned",
        "add-cheater": "flagged as cheater",
        "remove-cheater": "unflagged as cheater",
        "vendors": "is using vendors command",
        "analyze": "is trying to analyze",
        "compare": "is trying to compare",
    }

    PLATFORMS = {
        "global": "Global",
        "pc": "PC / Ubisoft Connect",
        "uplay": "PC / Ubisoft Connect",
        "xbl": "Xbox Live",
        "xbox": "Xbox Live",
        "ps": "PlayStation Network",
        "psn": "PlayStation Network",
        "playstation": "PlayStation Network",
    }

    BOTS = {"isac-v2": "ISAC V2"}

    def __init__(
        self,
        log_type: str = "test",
        command: str = "register",
        platform: str = "pc",
        query_str: str = "None",
        identifier: str = "None",
        server_id: int = 0,
        server_name: str = "Server Name",
        user_id: int = 0,
        user_name: str = "User Name",
        is_cheater: bool = False,
        is_boosted: bool = False,
        is_cheater_companion: bool = False,
    ) -> None:
        config: Config = Config()
        self.publish_log: PublishLog = PublishLog()
        self.logger = Logger("LogFactory").get_logger()

        self.log_type = log_type
        self.command = command
        self.platform = platform
        self.query_str = query_str
        self.identifier = identifier
        self.server_id = server_id
        self.server_name = server_name
        self.user_id = user_id
        self.user_name = user_name
        self.bot_variant = config.env().get("BOT_VARIANT", "str", "isac-v2-master")
        self.now = time.strftime("%Y-%m-%d %H:%M:%S")
        # Flags from the constructor
        self.is_cheater = is_cheater
        self.is_boosted = is_boosted
        self.is_cheater_companion = is_cheater_companion

    def _get_platform(self) -> str:
        return self.PLATFORMS.get(self.platform, "Undefined Platform")

    def _get_log_type(self) -> str:
        return self.LOG_TYPES.get(self.log_type, "Unknown Log Type")

    def _get_action(self) -> str:
        return self.LOG_ACTIONS.get(self.command, "performed an unknown action")

    def _get_flags(self) -> str:
        """Determines which flags to include in the log message."""
        flags = []

        if self.is_boosted:
            flags.append("[boosted]")
        elif self.is_cheater:
            flags.append("[cheater]")

        if self.is_cheater_companion:
            flags.append("[cheater-companion]")

        return " ".join(flags)

    def build_log_text(self) -> str:
        """Generates a structured log message with flags."""
        flags = self._get_flags()
        return (
            f"[{self.bot_variant}][{self._get_log_type()}][{self._get_platform()}]: "
            f"[{self.user_name}] from [{self.server_name}] {self._get_action()} [{self.query_str}]{flags} on [{self.now}]"
        )

    def add_custom_message_stamps(self) -> str:
        return f"[{self.bot_variant}][{self._get_log_type()}][{self._get_platform()}]: "

    def log_to_database(self, custom_message: str = None):
        """Save the log entry to the database."""
        log_message = (
            f"{self.add_custom_message_stamps()}{custom_message}"
            if custom_message
            else self.build_log_text()
        )

        # Create log entry in DiscordLog
        log_entry = DiscordLog.create(
            discord_user_id=self.user_id,
            discord_user_name=self.user_name,
            discord_server_id=self.server_id,
            discord_server_name=self.server_name,
            command=self.command,
            platform=self.platform,
            query_text=self.query_str,
            username=self.query_str
            if self.command in ["track", "me", "register"]
            else None,
            identifier=self.identifier,
            is_cheater=self.is_cheater,
            is_boosted=self.is_boosted,
            is_cheater_companion=self.is_cheater_companion,
            general_text=log_message,  # Use the generated log message as general text
            created_at=self.now,
            updated_at=self.now,
        )

        # Confirm log saved
        self.logger.info(f"Log saved to database with ID: {log_entry.id}")
        self.publish_log.publish_to_queue(log_message)

    def log(self, level: str = "INFO"):
        """Log the message with a specific level."""
        log_message = self.build_log_text()
        print(f"{level}: {log_message}")
