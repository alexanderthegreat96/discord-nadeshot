from typing import Dict
from utils.guild_wrapper import GuildWrapper
from utils.member_wrapper import MemberWrapper
from utils.message_wrapper import MessageWrapper
from utils.channel_wrapper import ChannelWrapper


class ServerMapFactory:
    @staticmethod
    def create_server_dto(guild: GuildWrapper) -> Dict:
        return {
            "discord_server_id": guild.get_guild_id(),
            "name": guild.get_guild_name(),
            "member_count": guild.get_member_count(),
            "owner_id": guild.get_owner().id if guild.get_owner() else None,
            "owner_name": str(guild.get_owner()) if guild.get_owner() else None,
            "created_at": guild.get_creation_date(),
            "age_days": guild.get_age_in_days(),
            "icon_url": guild.get_icon_url(),
            "description": guild.get_description(),
            "premium_tier": guild.get_premium_tier(),
            "boost_count": guild.get_boost_count(),
            "features": guild.get_features(),
            "verification_level": str(guild.get_verification_level())
            if guild.get_verification_level()
            else None,
        }

    @staticmethod
    def create_user_dto(member: MemberWrapper) -> Dict:
        return {
            "discord_user_id": member.get_id(),
            "username": member.get_username(),
            "global_name": member.get_global_name(),
            "discriminator": member.get_discriminator(),
            "full_username": f"{member.get_username()}#{member.get_discriminator()}",
            "is_bot": member.is_bot(),
            "display_name": member.get_display_name(),
            "mention": member.get_mention(),
            "created_at": member.get_created_at(),
            "age_in_days": member.get_age_in_days(),
            "joined_at": member.get_joined_at(),
            "nickname": member.get_nickname(),
            "pending": member.is_pending(),
            "premium_since": member.get_premium_since(),
            "public_flags": member.get_public_flags().all(),
            "roles": member.get_roles(),
            "top_role": member.get_top_role(),
            "status": member.get_status().name,
            "activity": str(member.get_activity()) if member.get_activity() else None,
            "boosting_since": member.get_premium_since(),
            "mobile_status": member.get_mobile_status().name,
            "desktop_status": member.get_desktop_status().name,
            "web_status": member.get_web_status().name,
            "guild_id": member.get_guild().id,
            "guild_name": member.get_guild().name,
            "avatar_url": member.get_avatar(),
            "banner_url": member.get_banner(),
            "default_avatar_url": member.get_default_avatar(),
            "guild_avatar_url": member.get_guild_avatar(),
            "accent_color": str(member.get_accent_color())
            if member.get_accent_color()
            else None,
        }

    @staticmethod
    def create_message_dto(message: MessageWrapper, event: str = "create") -> Dict:
        return {
            "discord_message_id": message.get_message_id(),
            "content": message.get_content(),
            "channel_name": message.get_channel_name(),
            "channel_id": message.get_channel_id(),
            "author_id": message.get_author_id(),
            "author_name": message.get_author_name(),
            "global_name": message.get_global_name(),
            "author_is_bot": message.is_author_bot(),
            "guild_name": message.get_guild_name(),
            "guild_id": message.get_guild_id(),
            "message_type": str(message.get_message_type()),
            "message_flags": str(message.get_message_flags()),
            "created_at": message.get_message_creation_time(),
            "event": event,
        }

    @staticmethod
    def create_edit_message_dto(before: MessageWrapper, after: MessageWrapper) -> Dict:
        return {
            "old_message": ServerMapFactory.create_message_dto(before, "update"),
            "new_message": ServerMapFactory.create_message_dto(after, "update"),
            "event": "update",
        }

    @staticmethod
    def create_channel_dto(channel: ChannelWrapper) -> Dict:
        return {
            "discord_channel_id": channel.get_id(),
            "name": channel.get_name(),
            "type": channel.get_type(),
            "guild_id": channel.get_guild_id(),
            "guild_name": channel.get_guild_name(),
            "position": channel.get_position(),
            "category_id": channel.get_category_id(),
            "category_name": channel.get_category_name(),
            "topic": channel.get_topic(),
            "is_nsfw": channel.is_nsfw(),
            "created_at": channel.get_created_at(),
        }
