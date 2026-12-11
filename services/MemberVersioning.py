from utils.member_wrapper import MemberWrapper
from core.Logger import Logger
from models.DiscordUser import DiscordUser
from models.UserSubscription import UserSubscription
from datetime import datetime
from dateutil.relativedelta import relativedelta
from utils.user_info import UserInfo
from services.PublishLog import PublishLog


class MemberVersioning:
    def __init__(self, member: MemberWrapper, logger: Logger):
        self.user: MemberWrapper = member
        self.logger: Logger = logger

        self.publish_log: PublishLog = PublishLog()

    def set_subscription(self) -> None:
        if self.user.get_id() != 0:
            if not UserSubscription.where(
                "discord_user_id", "=", self.user.get_id()
            ).first():
                sub_data: dict = {
                    "discord_user_id": self.user.get_id(),
                    "expires_at": (datetime.now() + relativedelta(hours=48)).strftime(
                        "%Y-%m-%d"
                    ),
                    "plan_type": "trial",
                    "is_premium": 0,
                    "is_permanent": 0,
                }

                # staff members that own servers
                # have their subscription set to unlimited

                user_info = UserInfo(self.user.get_id())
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

    def main(self) -> None:
        if not self.user.is_bot():
            # Check if the user exists in the database
            if (
                not DiscordUser.where("discord_user_id", "=", self.user.get_id())
                .where("discord_user_name", "=", self.user.get_username())
                .first()
            ):
                try:
                    # Insert a new record into the database
                    DiscordUser.create(
                        {
                            "discord_user_id": self.user.get_id(),
                            "discord_user_name": self.user.get_username(),
                            "global_name": self.user.get_global_name(),
                            "is_bot": int(self.user.is_bot()),
                            "age_in_days": self.user.get_age_in_days(),
                            "signup_date": self.user.get_created_at(),
                        }
                    )
                    self.logger.success(
                        f"Created a new user entry for: {self.user.get_username()}"
                    )
                except Exception as e:
                    self.logger.warning(
                        f"There was an issue attempting to insert a new user in discord_users: {e}"
                    )
            else:
                try:
                    # Update an existing user
                    DiscordUser.where("discord_user_id", "=", self.user.get_id()).where(
                        "discord_user_name", "=", self.user.get_username()
                    ).update(
                        {
                            "age_in_days": self.user.get_age_in_days(),
                        }
                    )
                    self.logger.success(
                        f"Updated user entry for: {self.user.get_username()}"
                    )
                except Exception as e:
                    self.logger.warning(
                        f"There was an issue attempting to update an existing user in discord_users: {e}"
                    )
