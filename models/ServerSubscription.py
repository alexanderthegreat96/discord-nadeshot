from masoniteorm.models import Model
from masoniteorm.relationships import has_one, belongs_to
from datetime import datetime, date


class ServerSubscription(Model):
    __table__ = "server_subscriptions"
    __casts__ = {
        "discord_server_id": "int",
        "discord_owner_id": "int",
        "is_premium": "bool",
        "is_permanent": "bool",
    }
    __fillable__ = [
        "discord_server_id",
        "discord_owner_id",
        "expires_at",
        "plan_type",
        "is_premium",
        "is_permanent",
    ]

    @belongs_to("discord_server_id", "discord_server_id")
    def discord_server(self):
        from models.DiscordServer import DiscordServer

        return DiscordServer

    def is_active(self) -> bool:
        """
        Check if the subscription is active.

        Returns:
            bool: True if the subscription is active, False otherwise.
        """
        if self.is_permanent:
            return True

        if self.expires_at:
            try:
                exp_value = self.expires_at
                expiration_date = None

                # Handle different possible types of expires_at
                if isinstance(exp_value, date):
                    expiration_date = exp_value
                elif isinstance(exp_value, datetime):
                    expiration_date = exp_value.date()
                elif isinstance(exp_value, str):
                    # Parse the string using the known MySQL 'Y-m-d' format
                    expiration_date = datetime.strptime(exp_value, "%Y-%m-%d").date()
                else:
                    raise ValueError(
                        f"Unknown type for expires_at: {type(self.expires_at)}"
                    )

                current_date = datetime.now().date()
                return expiration_date > current_date

            except Exception as e:
                print(
                    f"Error processing expiration date for subscription {self.id}: {e}"
                )
                return False

        return False

    @has_one("entity_id", "discord_server_id")
    def notification(self):
        from models.Notification import Notification

        return Notification
