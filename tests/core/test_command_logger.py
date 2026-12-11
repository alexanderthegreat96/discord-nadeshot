"""Unit tests for core.CommandLogger module."""

import pytest
from unittest.mock import MagicMock, patch
from core.CommandLogger import CommandLogger
from core.Logger import Logger


@pytest.mark.unit
class TestCommandLogger:
    """Test suite for CommandLogger class."""

    @patch("core.CommandLogger.Config")
    def test_command_logger_initialization(
        self, mock_config_class, mock_discord_context, mock_logger
    ):
        """Test CommandLogger initialization."""
        mock_config = MagicMock()
        mock_env = MagicMock()
        mock_env.get.return_value = "test-bot-v1"
        mock_config.env.return_value = mock_env
        mock_config_class.return_value = mock_config

        command_logger = CommandLogger(
            logger=mock_logger,
            context=mock_discord_context,
            command_data={"command": "test"},
        )

        assert command_logger.logger == mock_logger
        assert command_logger.command_data == {"command": "test"}

    @patch("core.CommandLogger.Config")
    def test_command_logger_without_command_data(
        self, mock_config_class, mock_discord_context, mock_logger
    ):
        """Test CommandLogger initialization without command_data."""
        mock_config = MagicMock()
        mock_env = MagicMock()
        mock_env.get.return_value = "test-bot-v1"
        mock_config.env.return_value = mock_env
        mock_config_class.return_value = mock_config

        command_logger = CommandLogger(logger=mock_logger, context=mock_discord_context)

        assert command_logger.command_data is None

    @patch("core.CommandLogger.Config")
    def test_command_logger_gets_bot_variant(
        self, mock_config_class, mock_discord_context, mock_logger
    ):
        """Test that CommandLogger retrieves bot variant from config."""
        mock_config = MagicMock()
        mock_env = MagicMock()
        mock_env.get.return_value = "custom-bot-variant"
        mock_config.env.return_value = mock_env
        mock_config_class.return_value = mock_config

        command_logger = CommandLogger(logger=mock_logger, context=mock_discord_context)

        assert command_logger.bot_variant == "custom-bot-variant"

    @patch("core.CommandLogger.PublishCommandLogger")
    @patch("core.CommandLogger.Config")
    def test_command_logger_log_method(
        self, mock_config_class, mock_publisher, mock_discord_context, mock_logger
    ):
        """Test that log method calls logger.info."""
        mock_config = MagicMock()
        mock_env = MagicMock()
        mock_env.get.return_value = "test-bot-v1"
        mock_config.env.return_value = mock_env
        mock_config_class.return_value = mock_config

        command_logger = CommandLogger(
            logger=mock_logger,
            context=mock_discord_context,
            command_data={"action": "test_action"},
        )

        command_logger.log()

        # Verify logger.info was called
        mock_logger.info.assert_called_once()
        # the publisher hook (ISAC v2: CommandLog table) receives the data
        kwargs = mock_publisher.call_args.kwargs
        assert kwargs["bot_variant"] == "test-bot-v1"
        assert kwargs["command_data"] == {"action": "test_action"}
        mock_publisher.return_value.main.assert_called_once()

    @patch("core.CommandLogger.Config")
    def test_command_logger_creates_message_wrapper(
        self, mock_config_class, mock_discord_context, mock_logger
    ):
        """Test that CommandLogger creates MessageWrapper."""
        mock_config = MagicMock()
        mock_env = MagicMock()
        mock_env.get.return_value = "test-bot-v1"
        mock_config.env.return_value = mock_env
        mock_config_class.return_value = mock_config

        command_logger = CommandLogger(logger=mock_logger, context=mock_discord_context)

        assert command_logger.message_wrapper is not None


class TestIsacPublishCommandLogger:
    """ISAC v2: every command is stored in the CommandLog table."""

    def test_creates_command_log_row(self):
        from unittest.mock import MagicMock, patch
        from services.PublishCommandLogger import PublishCommandLogger

        wrapper = MagicMock()
        wrapper.get_author_id.return_value = 7
        wrapper.get_guild_id.return_value = 9
        wrapper.get_content.return_value = "/dth kill bob"
        command_log = MagicMock()
        with patch("services.PublishCommandLogger.CommandLog", new=command_log):
            PublishCommandLogger(
                MagicMock(), MagicMock(), {"name": "Kill"}, wrapper, "isac-v2-master"
            ).main()
        command_log.create.assert_called_once_with(
            {
                "bot_variant": "isac-v2-master",
                "discord_user_id": 7,
                "discord_server_id": 9,
                "message": "/dth kill bob",
                "command_data": '{"name": "Kill"}',
            }
        )
