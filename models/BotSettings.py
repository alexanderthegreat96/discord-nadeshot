from masoniteorm.models import Model


class BotSettings(Model):
    __table__ = "bot_settings"
    __fillable__ = ["setting_key", "value"]

    @classmethod
    def get_setting(cls, setting_key: str):
        """
        Fetch a setting by its key from the database.
        """
        setting = cls.where("setting_key", setting_key).first()
        return setting.setting_value if setting else None

    @classmethod
    def get_minimum_user_age(cls):
        """
        Fetch the minimum user age setting from the database.
        """
        return (
            int(cls.get_setting("minimum_user_age")) or 100
        )  # Default to 100 if not found

    @classmethod
    def get_minimum_server_age(cls):
        """
        Fetch the minimum server age setting from the database.
        """
        return (
            int(cls.get_setting("minimum_server_age")) or 100
        )  # Default to 100 if not found

    @classmethod
    def get_server_limit(cls):
        """
        Fetch the server limit setting from the database.
        """
        return int(cls.get_setting("server_limit")) or 99  # Default to 99 if not found
