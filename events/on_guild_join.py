from core.Logger import Logger
from utils.guild_wrapper import GuildWrapper
from services.ServerVersioning import ServerVersioning
from utils.server_info import ServerInfo
from utils.user_info import UserInfo
from models.BotSettings import BotSettings
from services.PublishLog import PublishLog
from core.Cache import Cache
from core.Config import Config
from models.LeftServer import LeftServer


class OnGuildJoin:
    def __init__(self, guild, bot):
        self.guild = guild
        self.bot = bot  # Consider removing if not used at all.

        self.cache = Cache()
        self.config = Config()

        self.guild_wrapper = GuildWrapper(self.guild)
        self.logger = Logger("Event: OnGuildJoin").get_logger()
        self.server_versioning = ServerVersioning(self.guild_wrapper, self.logger)
        self.server_info = ServerInfo(self.guild_wrapper.get_guild_id())

        self.publish_log = PublishLog()

    def _wipe_left_server_entry(self, server_id: int) -> None:
        """Removes any record of the server from the LeftServer model."""
        try:
            entry = LeftServer.where("discord_server_id", "=", server_id).first()
            if entry:
                entry.delete()
        except Exception as e:
            self.publish_log.publish_to_queue(
                f"Unable to wipe left server entry for server_id={server_id}. Error: {e}"
            )

    async def main(self):
        try:
            # Run versioning operations and any initial queue tasks
            self.server_versioning.main()

            # The member list needs the SERVER_MEMBERS intent; without it
            # guild.members only holds a few cached members, so skip the sync.
            if self.bot.intents.members:
                self.server_versioning.batch_queue_members()
            else:
                self.logger.info(
                    f"Member sync skipped for {self.guild_wrapper.get_guild_name()}: "
                    "SERVER_MEMBERS intent is off."
                )

            # 1) Check if server is banned
            if self.server_info.is_banned_server():
                self.logger.error(
                    f"The bot cannot join {self.guild_wrapper.get_guild_name()} as the server is banned."
                )
                await self.dm_owner(
                    f"The bot cannot join {self.guild_wrapper.get_guild_name()} as the server is banned."
                )
                await self.leave_guild()
                self.publish_log.publish_to_queue(
                    f"The bot cannot join {self.guild_wrapper.get_guild_name()} because it is banned."
                )
                return

            # 2) Check if the bot is already in the server
            if self.server_info.bot_has_already_joined():
                self.logger.error(
                    f"The tracker has already joined: {self.guild_wrapper.get_guild_name()}. Cannot add it again."
                )
                await self.dm_owner(
                    f"The bot cannot join {self.guild_wrapper.get_guild_name()} again as it is already present."
                )
                await self.leave_guild()
                self.publish_log.publish_to_queue(
                    f"The tracker has already joined the server: {self.guild_wrapper.get_guild_name()}."
                )
                return

            # Determine if we're allowed to join
            owner_info = UserInfo(self.guild_wrapper.get_owner_id())
            is_staff_owned = owner_info.is_staff()
            is_whitelisted = self.server_info.is_whitelisted_server()
            meets_age_requirement = (
                self.guild_wrapper.get_age_in_days()
                >= BotSettings.get_minimum_server_age()
            )

            # If the server does not meet any of the join requirements, leave
            if not (is_staff_owned or is_whitelisted or meets_age_requirement):
                self.logger.warning(
                    f"Server: {self.guild_wrapper.get_guild_name()} does not meet the requirements. Leaving..."
                )
                await self.dm_owner(
                    f"Your server: {self.guild_wrapper.get_guild_name()} does not meet the bot's requirements. "
                    "The bot will now leave."
                )
                await self.leave_guild()
                self.publish_log.publish_to_queue(
                    f"Server: {self.guild_wrapper.get_guild_name()} does not meet minimum requirements."
                )
                return

            # --- If we get here, the server is allowed to join ---
            self.server_versioning.join_server()
            self.server_versioning.set_subscription()
            self.server_versioning.whitelist_staff_server()

            # Log success
            # (If your custom logger doesn't have 'success', replace with logger.info or equivalent)
            self.logger.success(
                f"Bot successfully joined: {self.guild_wrapper.get_guild_name()}"
            )

            # DM the owner with a welcome message
            await self.dm_owner(
                f"The bot has successfully joined your server: {self.guild_wrapper.get_guild_name()}!\n"
                "Please note: In 48 hours, the system will leave automatically IF no active subscription is found.\n"
                "To see command help, please run: [/dth help]"
            )

            # Clean up any left-server record
            self._wipe_left_server_entry(self.guild_wrapper.get_guild_id())

            # Publish a log message
            message = f"The bot just joined: {self.guild_wrapper.get_guild_name()}"
            self.publish_log.publish_to_queue(message)

        except Exception as e:
            self.logger.error(f"An error occurred while processing OnGuildJoin: {e}")
            self.publish_log.publish_to_queue(
                f"An error occurred while processing OnGuildJoin event: {e}"
            )

    async def dm_owner(self, message: str):
        """Send a direct message to the server owner."""
        try:
            owner = await self.guild_wrapper.fetch_owner()
            if owner:
                await owner.send(message)
                self.logger.info(f"Sent DM to owner: {owner.name}")
            else:
                self.logger.warning("Could not fetch the server owner.")
        except Exception as e:
            self.logger.error(f"Failed to send DM to the server owner: {e}")

    async def leave_guild(self):
        """Make the bot leave the guild."""
        try:
            await self.guild.leave()
            self.logger.info(f"Bot left the guild: {self.guild.name}")
        except Exception as e:
            self.logger.error(f"Failed to make the bot leave the guild: {e}")
