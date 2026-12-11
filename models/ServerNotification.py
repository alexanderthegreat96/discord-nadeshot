from masoniteorm.models import Model


class ServerNotification(Model):
    __timestamps__ = False
    __table__ = "server_notifications"
    __casts__ = {"discord_server_id": "int", "channel_id": "int"}
    __fillable__ = ["discord_server_id", "channel_id", "notification_type"]
