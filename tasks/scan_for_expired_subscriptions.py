from services.QueueMessageProcessor import QueueMessageProcessor
from services.PublishLog import PublishLog
from models.DiscordServer import DiscordServer
from models.ServerSubscription import ServerSubscription


class ScanForExpiredSubscriptions:
    def __init__(self, bot, logger):
        self.bot = bot
        self.logger = logger

        self.queue_message_processor: QueueMessageProcessor = QueueMessageProcessor(
            self.logger
        )
        self.publish_log: PublishLog = PublishLog()

    async def main(self) -> None:
        self.logger.info("Task: ScanForExpiredSubscriptions has started...")

        servers_with_subscriptions = DiscordServer.where_has(
            "subscription", lambda query: query.where("is_permanent", 0)
        ).get()

        if not servers_with_subscriptions:
            self.logger.info("No server subscriptions to process.")
            return

        for server in servers_with_subscriptions:
            if server.subscription:
                subscription = server.subscription
                if not subscription.is_active():
                    send = self.queue_message_processor.send_to_queue(
                        "REDIS_SERVER_LEAVE_QUEUE",
                        str(server.discord_server_id),
                        True,
                        str(server.discord_server_id),
                    )
                    if send["status"]:
                        self.publish_log.publish_to_queue(
                            f"Server: {server.discord_server_name} added to leave-queue due to expire subscription."
                        )
                        self.logger.success(
                            f"Server: {server.discord_server_name} added to leave-queue due to expiried subscription"
                        )

        server_subscriptions = ServerSubscription.where("is_permanent", "=", 0).get()
        if server_subscriptions:
            for subscription in server_subscriptions:
                if not subscription.is_active():
                    send = self.queue_message_processor.send_to_queue(
                        "REDIS_SERVER_LEAVE_QUEUE",
                        str(subscription.discord_server_id),
                        True,
                        str(subscription.discord_server_id),
                    )
                    if send["status"]:
                        self.publish_log.publish_to_queue(
                            f"Server: {server.discord_server_name} added to leave-queue due to expired subscription."
                        )
                        self.logger.success(
                            f"Server: {subscription.discord_server_id} added to leave-queue due to expired subscrption."
                        )
