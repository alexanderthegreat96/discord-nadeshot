from discord.ext import commands
from core.Logger import Logger
from core.Cache import Cache
from core.Config import Config
from core.EnvParser import is_json
from models.DiscordUser import DiscordUser
import json
from services.PublishLog import PublishLog


class SyncMembers:
    def __init__(self, bot: commands.Bot, logger: Logger):
        self.bot: commands.Bot = bot
        self.logger: Logger = logger
        self.cache: Cache = Cache()
        self.config: Config = Config()
        self.publish_log = PublishLog()

        self.queue_name = self.config.env().get(
            "REDIS_MEMBER_SYNC_QUEUE", "str", "sync-members"
        )

    def process_queue(self):
        """Process the Redis queue in a separate thread."""
        members = []

        def process_msg(data):
            if data and is_json(data):
                members.append(json.loads(data))
                self.logger.info(f"Message processed from queue: {data}")

        self.cache.process_queue(self.queue_name, process_msg, True)
        self.batch_insert_members(members)

    def batch_insert_members(self, members: list = None) -> None:
        """
        Batch insert members into the database, ensuring no duplicates based on
        discord_user_id and discord_user_name.

        Args:
            members (list): List of member data from the queue.
        """
        if not members:
            return

        # Extract unique identifiers (discord_user_id and discord_user_name)
        unique_members = {
            (member["discord_user_id"], member["discord_user_name"])
            for member in members
        }

        # Fetch existing users from the database based on both discord_user_id and discord_user_name
        existing_users = (
            DiscordUser.where_in("discord_user_id", [um[0] for um in unique_members])
            .where_in("discord_user_name", [um[1] for um in unique_members])
            .get()
        )
        existing_users_set = {
            (user.discord_user_id, user.discord_user_name) for user in existing_users
        }

        # Filter out already existing users
        new_members = [
            {
                "discord_user_id": member["discord_user_id"],
                "discord_user_name": member["discord_user_name"],
                "global_name": member["global_name"],
                "is_bot": member["is_bot"],
                "age_in_days": member["age_in_days"],
                "signup_date": member["signup_date"],
            }
            for member in members
            if (member["discord_user_id"], member["discord_user_name"])
            not in existing_users_set
        ]

        if new_members:
            try:
                # Insert new members
                DiscordUser.bulk_create(new_members)
                self.logger.info(
                    f"Inserted {len(new_members)} new members into the database."
                )
            except Exception as e:
                self.logger.error(f"Error inserting members: {e}")
                self.publish_log.publish_to_queue(f"Error inserting members: {e}")
        else:
            self.logger.info("No new members to insert.")

    async def main(self) -> None:
        # begin to process everything under the redis queue
        # sync:members
        # the queue contains discord_user_id and discord_user_name
        # these are send to the queue by the OnServerJoin Event

        self.logger.info("Task: SyncMembers has started...")
        self.process_queue()
