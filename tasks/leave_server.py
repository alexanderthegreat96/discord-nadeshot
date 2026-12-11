import asyncio
from discord.ext import commands

from core.Logger import Logger
from services.PublishLog import PublishLog
from services.QueueMessageProcessor import QueueMessageProcessor
from core.EnvParser import is_integer
from services.DiscordApi import DiscordApi
from core.Config import Config
from models.DiscordServer import DiscordServer
from models.ServerSubscription import ServerSubscription
from models.ServerNotification import ServerNotification
from models.LeftServer import LeftServer


class LeaveServer:
    """
    A task that processes requests to remove the bot from certain Discord servers.
    It reads server IDs from a queue, calls the Discord API to leave,
    and cleans up related subscription data if necessary.
    """

    def __init__(self, bot: commands.Bot, logger: Logger):
        self.bot: commands.Bot = bot
        self.logger: Logger = logger

        self.queue_message_processor: QueueMessageProcessor = QueueMessageProcessor(
            self.logger
        )
        self.publish_log: PublishLog = PublishLog()
        self.discord_api: DiscordApi = DiscordApi()

        self.config: Config = Config()
        self.bot_name: str = self.config.env().get("BOT_NAME", "str", "ISAC-V2")

    def _parse_server_id(self, message: str) -> int:
        """
        Converts the queue message to an integer server ID if valid; otherwise returns 0.
        """
        return int(message) if is_integer(message) else 0

    def _wipe_subscription(self, server_id: int) -> None:
        """
        Deletes any subscription records for the given server ID to prevent
        leftover data when the bot leaves the server.
        """
        try:
            sub = ServerSubscription.where("discord_server_id", "=", server_id).first()
            if sub:
                sub.delete()
        except Exception as e:
            self.publish_log.publish_to_queue(
                f"Unable to wipe subscription for server_id={server_id}. Error: {e}"
            )

    def _wipe_server_notifications(self, server_id: int) -> None:
        try:
            notifications = ServerNotification.where(
                "discord_server_id", "=", server_id
            ).first()
            if notifications:
                notifications.delete()
        except Exception as e:
            self.publish_log.publish_to_queue(
                f"Unable to wipe server notification entries for server_id={server_id}. Error: {e}"
            )

    def _handle_leave_request(self, server_id: int) -> None:
        """
        Leaves the specified server via the Discord API and, if successful,
        cleans up the server's subscription record and notifies the owner.
        """
        if server_id == 0:
            self.logger.info("Received invalid server_id=0. Skipping.")
            return

        # Fetch server details
        server_data = DiscordServer.where("discord_server_id", "=", server_id).first()
        server_name: str = "N/A"
        owner_name: str = "N/A"
        owner_id: int = 0

        if server_data.left_server:
            self.logger.info(f"Skipped server: {server_name}. Already left that place.")
            return

        if server_data:
            server_name = server_data.discord_server_name or "N/A"
            if server_data.server_owner:
                owner_name = server_data.server_owner.discord_user_name or "N/A"
                owner_id = server_data.server_owner.discord_user_id or 0

        self.logger.info(f"Attempting to leave server_id={server_id} ({server_name}).")
        response = self.discord_api.leave_guild(server_id)

        if response.get("status"):
            # Successfully left the server
            self.logger.info(f"Left server: {server_name}")
            self.publish_log.publish_to_queue(
                f"{self.bot_name} has left the server: {server_name}."
            )
            self._wipe_subscription(server_id)
            self._wipe_server_notifications(server_id)

            # Optionally notify the server owner
            if owner_id != 0:
                self.discord_api.send_dm(
                    user_id=owner_id,
                    data=(
                        f"{self.bot_name} has left **{server_name}**. "
                        "This may be due to an expired subscription or another reason."
                    ),
                )

            LeftServer.create({"discord_server_id": server_id})

        else:
            # API returned an error
            error_msg = response.get("error", "No error message available.")
            error_code = response.get("code", 0)
            self.logger.error(
                f"Error leaving server {server_name} ({server_id}): {error_msg}"
            )

            if error_code == 404:
                # Bot wasn't in the server
                self.publish_log.publish_to_queue(
                    f"Unable to leave server '{server_name}'. The bot was not found. "
                    f"Will wipe subscription anyway. Please notify the owner: {owner_name}."
                )
                self._wipe_subscription(server_id)
                self._wipe_server_notifications(server_id)

                LeftServer.create({"discord_server_id": server_id})
            else:
                # Some other error
                self.publish_log.publish_to_queue(
                    f"Unknown error leaving server '{server_name}': {error_msg}"
                )

    async def main(self):
        """
        Main task method that:
          1. Reads server IDs from the 'REDIS_SERVER_LEAVE_QUEUE'.
          2. Leaves each server in turn, pausing slightly between each to avoid rate limits.
        """
        self.logger.info("Task: LeaveServer has started...")

        server_ids = self.queue_message_processor.process_queue(
            queue_name_env_key="REDIS_SERVER_LEAVE_QUEUE",
            is_unique=True,
            process_function=self._parse_server_id,
        )

        if not server_ids:
            self.logger.info("No server IDs found in the queue.")
            return

        for server_id in server_ids:
            self._handle_leave_request(server_id)
            await asyncio.sleep(1.5)

        self.logger.info("Task: LeaveServer has finished.")
