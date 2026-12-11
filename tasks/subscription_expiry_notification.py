import pendulum
from discord.ext import commands

from core.Logger import Logger
from services.PublishMessage import PublishMessage
from services.PublishLog import PublishLog
from factory.EmbedFactory import EmbedFactory
from models.ServerSubscription import ServerSubscription
from models.Notification import Notification


class SubscriptionExpiryNotification:
    """
    A task that checks for server subscriptions expiring exactly 7 days from now
    and notifies the server owner via DM if they have not been notified yet.
    """

    def __init__(self, bot: commands.Bot, logger: Logger):
        self.bot: commands.Bot = bot
        self.logger: Logger = logger
        self.publish_message: PublishMessage = PublishMessage()
        self.publish_log: PublishLog = PublishLog()

    async def main(self):
        """
        Main entry point for the SubscriptionExpiryNotification task:
          1. Fetches subscriptions that expire exactly 7 days from now.
          2. Skips any that already have a 'subscription-expiration' notification sent.
          3. Sends a DM to the server owner with expiration details.
          4. Logs the notification and records it in the Notification model.
        """
        self.logger.info("Task: SubscriptionExpiryNotification has started...")

        now = pendulum.now()
        # Calculate the target date as a simple string in Y-m-d format
        target_date = now.add(days=7).to_date_string()  # e.g. "2025-02-17"

        # Get subscriptions that:
        #   - Have an expires_at date equal to target_date, and
        #   - Do NOT have a related notification where sent = 1 and notification_type = "subscription-expiration"
        # Get a list of subscription IDs that already have the notification sent.
        # Get notifications with the subscription-expiration sent.

        # Get notifications with the subscription-expiration sent.
        notified_notifications = (
            Notification.where("notification_type", "subscription-expiration")
            .where("sent", 1)
            .get()
        )

        # Extract the entity IDs from the notifications.
        notified_subscription_ids = [
            notification.entity_id for notification in notified_notifications
        ]

        # Log the notified IDs for debugging.
        self.logger.info(f"Notified subscription IDs: {notified_subscription_ids}")

        # Build the base query for subscriptions expiring on target_date.
        query = ServerSubscription.where("expires_at", "=", target_date).where(
            "is_permanent", "=", 0
        )

        # If there are any notified IDs, exclude them.
        if notified_subscription_ids:
            query = query.where_not_in(
                "discord_server_id", notified_subscription_ids
            )  # Ensure 'id' is the correct column name!

        subs_to_notify = query.get()

        if not subs_to_notify:
            self.logger.info("No subscription expiry notifications to send.")
            return

        # Process each qualifying subscription
        for sub in subs_to_notify:
            server_owner_id = sub.discord_owner_id
            server = sub.discord_server

            server_name = "N/A"
            user_name = "N/A"

            if server is not None:
                server_name = server.discord_server_name or "N/A"
                if server.server_owner:
                    user_name = server.server_owner.discord_user_name or "N/A"

            # Since expires_at is a simple date, format it accordingly.
            expires_at_str = sub.expires_at.strftime("%Y-%m-%d")

            # Build a DM embed for the server owner
            embed_dm = EmbedFactory.create_embed_json(
                title="Subscription Expiry Notification",
                description=(
                    f"Hello, {user_name}!\n\n"
                    f"Your Server Subscription for **{server_name}** "
                    f"will expire on **{expires_at_str}**. \nAround 7 days left.\n"
                    f"Access the patreon Link and Open a Ticket in the official discord.\n"
                    f"Patreon Link: https://www.patreon.com/c/isacsystems/shop\n"
                    f"Ticket Link: https://discord.com/channels/1014642951554613418/1228174726434918441"
                ),
                color="gold",
                footer={"text": "ISAC v2"},
            )

            # Send DM to the server owner (adjust to await if the method is async)
            self.publish_message.send_dm_message(
                user_id=server_owner_id, message=embed_dm
            )

            # Log success to console
            log_message = (
                f"Sent subscription expiration notification to user: {user_name} "
                f"for server: {server_name}. Expires on {expires_at_str}."
            )
            self.logger.success(log_message)

            # Publish a log to a queue or logging system
            self.publish_log.publish_to_queue(log_message)

            # Record that the notification has been sent
            Notification.create(
                {
                    "notification_type": "subscription-expiration",  # ensure consistency
                    "entity_id": sub.discord_server_id,
                    "sent": 1,
                }
            )

        self.logger.info("Task: SubscriptionExpiryNotification finished processing.")
