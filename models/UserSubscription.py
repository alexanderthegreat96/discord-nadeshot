from masoniteorm.models import Model


class UserSubscription(Model):
    __table__ = "user_subscriptions"
    __casts__ = {"discord_user_id": "int", "is_premium": "int", "is_permanent": "int"}
    __fillable__ = [
        "discord_user_id",
        "expires_at",
        "plan_type",
        "is_premium",
        "is_permanent",
    ]
