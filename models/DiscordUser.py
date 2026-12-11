from masoniteorm.models import Model
from masoniteorm.relationships import has_one


class DiscordUser(Model):
    __table__ = "discord_users"
    __casts__ = {
        "discord_user_id": "int",
        "is_bot": "bool",
        "age_in_days": "int",
    }
    __fillable__ = [
        "discord_user_id",
        "discord_user_name",
        "global_name",
        "is_bot",
        "age_in_days",
        "signup_date",
    ]

    @has_one("discord_user_id", "discord_user_id")
    def staff(self):
        """
        Define a one-to-one relationship with the Staff model.
        """
        from models.Staff import Staff

        return Staff

    def is_admin(self) -> bool:
        """
        Check if the user is an admin.
        """
        staff_record = self.staff.first()
        if staff_record:
            return staff_record.type.lower() in ["admin", "administrator"]
        return False

    def is_moderator(self) -> bool:
        """
        Check if the user is a moderator.
        """
        staff_record = self.staff.first()
        if staff_record:
            return staff_record.type.lower() in ["moderator", "mod"]
        return False

    def is_root(self) -> bool:
        """
        Check if the user is a root user.
        """
        staff_record = self.staff.first()
        if staff_record:
            return staff_record.type.lower() in ["root", "master"]
        return False

    @has_one("discord_user_id", "discord_user_id")
    def discord_profile(self):
        """
        Get the user profile entry if it exists
        """
        from models.DiscordProfile import DiscordProfile

        return DiscordProfile

    @has_one("discord_user_id", "discord_user_id")
    def user_subscription(self):
        from models.UserSubscription import UserSubscription

        return UserSubscription

    @has_one("discord_user_id", "discord_user_id")
    def whitelisted(self):
        from models.WhitelistedUser import WhitelistedUser

        return WhitelistedUser

    @has_one("discord_user_id", "discord_user_id")
    def is_banned(self):
        from models.BannedUser import BannedUser

        return BannedUser

    @has_one("discord_user_id", "discord_user_id")
    def cooldown_immune(self):
        from models.CooldownImmune import CooldownImmune

        return CooldownImmune
