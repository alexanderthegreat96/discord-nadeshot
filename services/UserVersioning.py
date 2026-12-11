from utils.user_wrapper import UserWrapper
from core.Logger import Logger
from models.DiscordUser import DiscordUser
from services.PublishLog import PublishLog
from utils.user_info import UserInfo
from models.UserSubscription import UserSubscription
from datetime import datetime
from dateutil.relativedelta import relativedelta
from core.Cache import Cache
from core.Config import Config
import json


class UserVersioning:
    def __init__(self, user: UserWrapper, logger: Logger):
        self.user: UserWrapper = user
        self.logger: Logger = logger
        self.cache: Cache = Cache()
        self.publish_log = PublishLog()
        self.config: Config = Config()

        cache_key: str = self.config.env().get(
            "DISCORD_USER_DATA_CACHE_KEY", "str", "discord-user"
        )
        self.user_cache_key: str = f"{cache_key}:{self.user.get_user_id()}"

        self.user_info: UserInfo = UserInfo(self.user.get_user_id())

    def has_cached_data(self) -> bool:
        cached_data: dict = self.cache.get_data(self.user_cache_key)
        return cached_data["status"]

    def save_cache_entry(self, user_data: dict) -> None:
        if self.has_cached_data():
            return

        # cache for 6 hours
        save_cache: dict = self.cache.set_data(
            self.user_cache_key, json.dumps(user_data), 21600
        )
        if not save_cache["status"]:
            self.logger.error(f"Unable to store cache data: {save_cache.get('error')}")

    def set_subscription(self) -> None:
        if self.user.get_user_id() != 0:
            if not UserSubscription.where(
                "discord_user_id", "=", self.user.get_user_id()
            ).first():
                sub_data: dict = {
                    "discord_user_id": self.user.get_user_id(),
                    "expires_at": (datetime.now() + relativedelta(hours=48)).strftime(
                        "%Y-%m-%d"
                    ),
                    "plan_type": "trial",
                    "is_premium": 0,
                    "is_permanent": 0,
                }

                # staff members that own servers
                # have their subscription set to unlimited

                user_info = UserInfo(self.user.get_user_id())
                if user_info and user_info.is_staff():
                    sub_data["expires_at"] = (
                        (datetime.now() + relativedelta(years=100)).strftime(
                            "%Y-%m-%d"
                        ),
                    )
                    sub_data["plan_type"] = "unlimited"
                    sub_data["is_premium"] = 1
                    sub_data["is_permanent"] = 1

                try:
                    UserSubscription.create(sub_data)

                    self.logger.success(
                        f"Created a new user subscription entry for: {self.user.get_username()} in user_subscriptions."
                    )

                except Exception as e:
                    warning_message: str = f"There was an issue attempting to insert a new user entry in user_subscriptions: {e}"
                    self.logger.warning(warning_message)
                    self.publish_log.publish_to_queue(warning_message)
            else:
                self.logger.info(
                    f"Skipping creating a new user subscription for {self.user.get_username()} as it already exists."
                )
        else:
            pass
            # # run updates if a member becomes a staff member
            # # they should have unlimited access
            # user_info = UserInfo(self.user.get_id())
            # if user_info and user_info.is_staff():
            #     UserSubscription.where('discord_user_id', '=', self.user.get_id()).update({
            #         'expires_at': (datetime.now() + relativedelta(years=1000)).strftime(
            #             "%Y-%m-%d"
            #         ),
            #         'plan_type': 'unlimited',
            #         'is_premium': 1,
            #         'is_permanent': 1
            #     })

    # implement user subscription here
    def main(self) -> None:
        # remove unnecessary database calls
        if self.has_cached_data():
            return

        # Check if the user exists in the database
        if (
            not DiscordUser.where("discord_user_id", "=", self.user.get_user_id())
            .where("discord_user_name", "=", self.user.get_full_username())
            .first()
        ):
            try:
                # Insert a new record into the database
                user_data: dict = {
                    "discord_user_id": self.user.get_user_id(),
                    "discord_user_name": self.user.get_full_username(),
                    "global_name": self.user.get_global_name(),
                    "is_bot": int(self.user.is_bot()),
                    "age_in_days": self.user.get_age_in_days(),
                    "signup_date": self.user.get_creation_date(),
                }

                DiscordUser.create(user_data)

                user_data["is_cooldown_immune"] = self.user_info.is_cooldown_immune()
                self.save_cache_entry(user_data)

                self.logger.success(
                    f"Created a new user entry for: {self.user.get_username()}"
                )

                self.set_subscription()
            except Exception as e:
                warning_message: str = f"There was an issue attempting to insert a new user in discord_users: {e}"
                self.logger.warning(warning_message)
                self.publish_log.publish_to_queue(warning_message)
        else:
            try:
                # Update an existing user
                DiscordUser.where(
                    "discord_user_id", "=", self.user.get_user_id()
                ).where("discord_user_name", "=", self.user.get_full_username()).update(
                    {
                        "age_in_days": self.user.get_age_in_days(),
                    }
                )

                self.save_cache_entry(
                    {
                        "discord_user_id": self.user.get_user_id(),
                        "discord_user_name": self.user.get_full_username(),
                        "global_name": self.user.get_global_name(),
                        "is_bot": int(self.user.is_bot()),
                        "age_in_days": self.user.get_age_in_days(),
                        "signup_date": self.user.get_creation_date(),
                        "is_cooldown_immune": self.user_info.is_cooldown_immune(),
                    }
                )

                self.logger.success(
                    f"Updated user entry for: {self.user.get_username()}"
                )
                self.set_subscription()
            except Exception as e:
                warning_message: str = f"There was an issue attempting to update an existing user in discord_users: {e}"
                self.logger.warning(warning_message)
                self.publish_log.publish_to_queue(warning_message)
