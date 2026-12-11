"""Unit tests for core.CooldownImmune module."""

import pytest
from unittest.mock import MagicMock, patch
from core.CooldownImmune import CooldownImmune


@pytest.mark.unit
class TestCooldownImmune:
    """Test suite for CooldownImmune class."""

    def test_cooldown_immune_initialization(self, mock_discord_context):
        """Test CooldownImmune initialization with context."""
        cooldown = CooldownImmune(mock_discord_context)

        assert cooldown.ctx == mock_discord_context
        assert cooldown.user_id == 0

    def test_cooldown_immune_initialization_with_user_id(self, mock_discord_context):
        """Test CooldownImmune initialization with user_id."""
        user_id = 123456789
        cooldown = CooldownImmune(mock_discord_context, user_id)

        assert cooldown.ctx == mock_discord_context
        assert cooldown.user_id == user_id

    @patch("core.CooldownImmune.CooldownImmuneHandler")
    def test_cooldown_immune_main_delegates_to_handler(
        self, mock_handler, mock_discord_context
    ):
        """main() returns whatever services/CooldownImmuneHandler decides."""
        mock_handler.return_value.main.return_value = False
        cooldown = CooldownImmune(mock_discord_context, 42)

        assert cooldown.main() is False
        mock_handler.assert_called_once_with(mock_discord_context, 42)

    def test_cooldown_immune_can_be_customized(self, mock_discord_context):
        """Test that CooldownImmune can be subclassed and customized."""

        class CustomCooldown(CooldownImmune):
            def main(self):
                if self.user_id in [123, 456]:
                    return True
                return False

        # User is in list
        cooldown1 = CustomCooldown(mock_discord_context, 123)
        assert cooldown1.main() is True

        # User is not in list
        cooldown2 = CustomCooldown(mock_discord_context, 789)
        assert cooldown2.main() is False

    def test_cooldown_immune_context_attribute(self, mock_discord_context):
        """Test that context is properly stored."""
        cooldown = CooldownImmune(mock_discord_context, 999)

        assert cooldown.ctx is not None
        assert cooldown.ctx.message is not None
        assert cooldown.ctx.author is not None

    def test_cooldown_immune_with_zero_user_id(self, mock_discord_context):
        """Test CooldownImmune with default user_id of 0."""
        cooldown = CooldownImmune(mock_discord_context, 0)

        assert cooldown.user_id == 0
        with patch("core.CooldownImmune.CooldownImmuneHandler") as mock_handler:
            mock_handler.return_value.main.return_value = True
            assert cooldown.main() is True

    def test_cooldown_immune_multiple_instances(self, mock_discord_context):
        """Test multiple CooldownImmune instances with different user IDs."""
        cooldown1 = CooldownImmune(mock_discord_context, 111)
        cooldown2 = CooldownImmune(mock_discord_context, 222)

        assert cooldown1.user_id == 111
        assert cooldown2.user_id == 222
        assert cooldown1.user_id != cooldown2.user_id


@pytest.mark.unit
class TestIsacCooldownImmuneHandler:
    """ISAC v2 immunity: Redis-cached user record first, database fallback."""

    def make(self, cached):
        from services.CooldownImmuneHandler import CooldownImmuneHandler

        with patch("services.CooldownImmuneHandler.Config"), patch(
            "services.CooldownImmuneHandler.Cache"
        ) as cache_cls, patch("services.CooldownImmuneHandler.UserInfo") as user_info_cls, patch(
            "services.CooldownImmuneHandler.Logger"
        ):
            cache_cls.return_value.get_data.return_value = cached
            handler = CooldownImmuneHandler(MagicMock(), 7)
        return handler, user_info_cls.return_value

    def test_uses_cached_flag(self):
        handler, user_info = self.make(
            {"status": True, "data": b'{"is_cooldown_immune": true}'}
        )
        assert handler.main() is True
        user_info.is_cooldown_immune.assert_not_called()

    def test_falls_back_to_database(self):
        handler, user_info = self.make({"status": False})
        user_info.is_cooldown_immune.return_value = False
        assert handler.main() is False
