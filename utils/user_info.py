from models.DiscordUser import DiscordUser
from datetime import datetime, date
from core.EnvParser import is_integer


class UserInfo:
    def __init__(self, discord_user_id: int):
        self.discord_user_id: int = discord_user_id

    def get_user_data(self) -> DiscordUser:
        """
        Retrieve the DiscordUser record from the database.
        """
        return DiscordUser.where("discord_user_id", "=", self.discord_user_id).first()

    def is_admin(self) -> bool:
        """
        Check if the user is an admin.
        """
        user_data: DiscordUser = self.get_user_data()

        if not user_data:
            return False

        return user_data.is_admin()

    def is_moderator(self) -> bool:
        """
        Check if the user is a moderator.
        """
        user_data: DiscordUser = self.get_user_data()

        if not user_data:
            return False

        return user_data.is_moderator()

    def is_root(self) -> bool:
        """
        Check if the user is a root user.
        """
        user_data: DiscordUser = self.get_user_data()

        if not user_data:
            return False

        return user_data.is_root()

    def is_staff(self) -> bool:
        """
        Check if the user is a staff member.
        """
        user_data: DiscordUser = self.get_user_data()

        if not user_data:
            return False

        return user_data.staff is not None

    def is_whitelisted(self) -> bool:
        user_data: DiscordUser = self.get_user_data()

        if not user_data:
            return False

        return user_data.whitelisted is not None

    def is_banned_user(self) -> bool:
        user_data = self.get_user_data()
        if not user_data:
            return False

        banned = user_data.is_banned
        if banned is not None:
            # Check for a permanent ban
            if banned.is_permanent == 1:
                return True

            # Process expiration logic if expires_at exists
            if banned.expires_at:
                try:
                    exp_value = banned.expires_at
                    expiration_date = None

                    # Handle various types of expires_at
                    if isinstance(exp_value, date):
                        expiration_date = exp_value
                    elif isinstance(exp_value, datetime):
                        expiration_date = exp_value.date()
                    elif isinstance(exp_value, str):
                        # Parse using the known MySQL 'Y-m-d' format
                        expiration_date = datetime.strptime(
                            exp_value, "%Y-%m-%d"
                        ).date()

                    # If conversion didn't yield a date, return False
                    if not expiration_date:
                        return False

                    current_date = datetime.now().date()
                    return expiration_date > current_date

                except Exception:
                    return False

        return False

    def has_active_subscription(self) -> bool:
        user_data = self.get_user_data()
        if not user_data:
            return False

        subscription = user_data.user_subscription
        if subscription is None:
            return False

        # Always active if permanent
        if subscription.is_permanent == 1:
            return True

        # Check for an expiration date
        if subscription.expires_at:
            try:
                exp_value = subscription.expires_at
                expiration_date = None

                # If already a date or datetime, handle accordingly
                if isinstance(exp_value, date):
                    expiration_date = exp_value
                elif isinstance(exp_value, datetime):
                    expiration_date = exp_value.date()
                elif isinstance(exp_value, str):
                    # Directly parse using the known MySQL 'Y-m-d' format
                    expiration_date = datetime.strptime(exp_value, "%Y-%m-%d").date()

                # If expiration_date couldn't be determined, fail gracefully
                if not expiration_date:
                    return False

                current_date = datetime.now().date()
                return expiration_date > current_date

            except Exception:
                return False

        return False

    def has_profile(self) -> bool:
        user_data: DiscordUser = self.get_user_data()

        if not user_data:
            return False

        return user_data.discord_profile is not None

    def get_user_age(self) -> int:
        user_data: DiscordUser = self.get_user_data()
        if not user_data:
            return 0

        return user_data.age_in_days if is_integer(user_data.age_in_days) else 0

    def is_cooldown_immune(self) -> bool:
        user_data: DiscordUser = self.get_user_data()
        if not user_data:
            return False

        if self.is_staff():
            return True

        return user_data.cooldown_immune is not None
