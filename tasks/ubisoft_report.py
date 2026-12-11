from discord.ext import commands
from core.Logger import Logger
from services.QueueMessageProcessor import QueueMessageProcessor
from core.Config import Config
from core.EnvParser import is_json
from utils.helpers import decode_byes_from_redis
from services.IsacApi import IsacApiWrapper
from factory.EmbedFactory import EmbedFactory, DISCORD_COLOR_MAP
from services.PublishMessage import PublishMessage
from services.DiscordApi import DiscordApi
import json


class UbisoftReport:
    def __init__(self, bot: commands.Bot, logger: Logger):
        self.bot: commands.Bot = bot
        self.logger: Logger = logger
        self.queue_message_processor: QueueMessageProcessor = QueueMessageProcessor(
            self.logger
        )
        self.isac_api: IsacApiWrapper = IsacApiWrapper()
        self.discord_api: DiscordApi = DiscordApi()
        self.publish_message: PublishMessage = PublishMessage()

    def process_function(self, message: str):
        if not message:
            return
        message: str = decode_byes_from_redis(message)
        if is_json(message):
            return json.loads(message)

    async def main(self):
        self.logger.info("Task: UbisoftReport has started...")
        cheaters: list = self.queue_message_processor.process_queue(
            "REDIS_UBISOFT_REPORT_QUEUE", self.process_function, True
        )

        if not cheaters:
            self.logger.info("No cheater reports to process. Exiting...")
            return

        for cheater in cheaters:
            discord_user_id: int = cheater.get("discord_user_id", None)
            identifier: str = cheater.get("identifier", None)
            platform: str = cheater.get("platform", None)

            if not identifier and not platform and not discord_user_id:
                continue

            self.logger.info(f"Now processing: {identifier} on {platform}...")

            self.isac_api.set_platform(platform)
            report: dict = self.isac_api.report_player(identifier)

            report_result_embed = None
            if not report["status"]:
                report_result_embed = EmbedFactory.create_embed_json(
                    title="ISAC v2 - Ubisoft Report System",
                    description=f"Issue sending report. Error: {report.get('error')}",
                    color=DISCORD_COLOR_MAP["red"],
                )
            else:
                report_result_embed = EmbedFactory.create_embed_json(
                    title="ISAC v2 - Ubisoft Report System",
                    description=f"Your report was submitted succesfuly.\n\nCase Number: {report.get('caseNumber')}",
                    color=DISCORD_COLOR_MAP["green"],
                    fields=[
                        {
                            "name": "Case ID",
                            "value": report.get("caseId"),
                            "inline": False,
                        },
                        {
                            "name": "Case Number",
                            "value": report.get("caseNumber"),
                            "inline": False,
                        },
                        {
                            "name": "Message Sent",
                            "value": report.get("messageSent"),
                            "inline": False,
                        },
                    ],
                )

            self.publish_message.send_dm_message(discord_user_id, report_result_embed)

        self.logger.info("Task: UbisoftReport has finished.")
