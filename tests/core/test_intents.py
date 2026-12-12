"""INTENTS parsing (core.Bot._get_intents) and intent-safe owner helpers."""

from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import discord
import pytest

from core.Bot import Bot
from utils.guild_wrapper import GuildWrapper


def _intents(raw):
    fake = SimpleNamespace(
        env=MagicMock(get=lambda key, *a, **k: raw if key == "INTENTS" else None),
        logging=MagicMock(),
        INTENT_ALIASES=Bot.INTENT_ALIASES,
    )
    return Bot._get_intents(fake), fake.logging


@pytest.mark.parametrize("raw", [None, "", [], "ALL", ["ALL"]])
def test_empty_or_all_enables_everything(raw):
    intents, _ = _intents(raw)
    assert intents == discord.Intents.all()


def test_default_is_discord_default():
    intents, log = _intents("DEFAULT")
    assert intents == discord.Intents.default()
    assert not intents.members and not intents.message_content
    log.warning.assert_called()  # MESSAGE_CONTENT-off warning


@pytest.mark.parametrize(
    "raw",
    [
        ["SERVER_MEMBERS", "MESSAGE_CONTENT"],
        '["SERVER_MEMBERS", "CONTENT"]',
        "SERVER_MEMBERS, CONTENT",
        "members | message_content",
    ],
)
def test_names_add_on_top_of_default(raw):
    intents, _ = _intents(raw)
    assert intents.members and intents.message_content
    assert not intents.presences
    assert intents.guilds and intents.guild_messages


def test_unknown_name_is_ignored_with_warning():
    intents, log = _intents("NOPE, PRESENCE")
    assert intents.presences
    assert any("NOPE" in str(c) for c in log.warning.call_args_list)


def _guild(owner=None, owner_id=123):
    guild = MagicMock(spec=discord.Guild)
    guild.owner = owner
    guild.owner_id = owner_id
    guild.fetch_member = AsyncMock()
    return guild


def test_owner_id_without_member_cache():
    wrapper = GuildWrapper(_guild(owner=None))
    assert wrapper.get_owner() is None
    assert wrapper.get_owner_id() == 123


@pytest.mark.asyncio
async def test_fetch_owner_falls_back_to_api():
    member = MagicMock()
    guild = _guild(owner=None)
    guild.fetch_member.return_value = member
    assert await GuildWrapper(guild).fetch_owner() is member
    guild.fetch_member.assert_awaited_once_with(123)


@pytest.mark.asyncio
async def test_fetch_owner_uses_cache_first():
    cached = MagicMock()
    guild = _guild(owner=cached)
    assert await GuildWrapper(guild).fetch_owner() is cached
    guild.fetch_member.assert_not_called()
