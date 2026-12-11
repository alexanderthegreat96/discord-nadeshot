from masoniteorm.models import Model


class SentCheater(Model):
    __table__ = "sent_cheaters"
    __timestamps__ = False
    __fillable__ = ["identifier"]
