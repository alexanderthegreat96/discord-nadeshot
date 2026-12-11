from masoniteorm.models import Model


class Notification(Model):
    __table__ = "notifications"
    __casts__ = {
        "entity_id": "int",
    }
    __fillable__ = ["notification_type", "entity_id", "sent"]
