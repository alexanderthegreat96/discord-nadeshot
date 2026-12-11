from models.DiscordServer import DiscordServer
from models.DiscordUser import DiscordUser
from datetime import datetime, date


class ServerInfo:
    def __init__(self, discord_server_id: int):
        self.discord_server_id = discord_server_id
        self._server_data: DiscordServer = None  # Cache server data for efficiency

    def server_data(self) -> DiscordServer:
        """
        Retrieve and cache server data to avoid redundant database queries.
        """
        if self._server_data is None:
            self._server_data = DiscordServer.where(
                "discord_server_id", self.discord_server_id
            ).first()
        return self._server_data

    def is_banned_server(self) -> bool:
        """
        Check if the server is banned.
        """
        server = self.server_data()
        if server:
            banned = server.banned_server
            if banned is not None:
                # If ban is permanent, always return True
                if banned.is_permanent == 1:
                    return True

                # Check expiration if exists
                if banned.expires_at:
                    try:
                        exp_value = banned.expires_at
                        expiration_date = None

                        # Determine the type of expires_at and convert/parse accordingly
                        if isinstance(exp_value, date):
                            expiration_date = exp_value
                        elif isinstance(exp_value, datetime):
                            expiration_date = exp_value.date()
                        elif isinstance(exp_value, str):
                            # Parse string using known MySQL 'Y-m-d' format
                            expiration_date = datetime.strptime(
                                exp_value, "%Y-%m-%d"
                            ).date()

                        # If conversion failed, treat as not banned
                        if not expiration_date:
                            return False

                        current_date = datetime.now().date()
                        return expiration_date > current_date

                    except Exception:
                        return False
        return False

    def bot_has_already_joined(self) -> bool:
        """
        Check if the bot has already joined the server.
        """
        server = self.server_data()
        if server:
            # Ensure proper querying of related model
            joined = server.joined_server
            return joined is not None
        return False

    def is_whitelisted_server(self) -> bool:
        """
        Check if the server is whitelisted.
        """
        server = self.server_data()
        if server:
            # Ensure proper querying of related model
            whitelisted = server.whitelisted_server
            return whitelisted is not None
        return False

    def get_owner(self):
        server = self.server_data()
        if server:
            return server.server_owner

    def has_active_subscription(self) -> bool:
        server_data = self.server_data()
        if not server_data:
            return False

        subscription = server_data.subscription
        if subscription is None:
            return False

        # If subscription is permanent, it's always active
        if subscription.is_permanent == 1:
            return True

        # Check for an expiration date
        if subscription.expires_at:
            try:
                exp_value = subscription.expires_at
                expiration_date = None

                # Handle different types of expires_at
                if isinstance(exp_value, date):
                    expiration_date = exp_value
                elif isinstance(exp_value, datetime):
                    expiration_date = exp_value.date()
                elif isinstance(exp_value, str):
                    # Parse using known MySQL 'Y-m-d' format
                    expiration_date = datetime.strptime(exp_value, "%Y-%m-%d").date()

                if not expiration_date:
                    return False

                current_date = datetime.now().date()
                return expiration_date > current_date

            except Exception:
                return False

        return False
