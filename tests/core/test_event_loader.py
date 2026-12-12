"""core.EventLoader: events/on_<name>.py files become discord.py listeners."""

import importlib.util
import json
from pathlib import Path
from unittest.mock import MagicMock

import discord
import pytest

import core.EventLoader as event_loader
from core.EventLoader import EventLoader, class_name_for

REPO = Path(__file__).resolve().parents[2]


@pytest.fixture
def bot_root(tmp_path, monkeypatch):
    """A temp bot folder with the real events catalog; from_root points at it."""
    (tmp_path / "events").mkdir()
    (tmp_path / "core").mkdir()
    (tmp_path / "core" / "events.json").write_text(
        (REPO / "core" / "events.json").read_text(encoding="utf-8"), encoding="utf-8"
    )
    monkeypatch.setattr(event_loader, "from_root", lambda rel: str(tmp_path / rel))
    return tmp_path


def path_import_from(root):
    def path_import(rel):
        spec = importlib.util.spec_from_file_location(rel, root / rel)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    return path_import


def write_event(root, event, body):
    (root / "events" / f"on_{event}.py").write_text(body, encoding="utf-8")


def make_loader(root, intents=None):
    bot = MagicMock()
    bot.intents = intents or discord.Intents.all()
    bot._enable_debug_events = False
    logger = MagicMock()
    return EventLoader(bot, path_import_from(root), logger), bot, logger


def listeners(bot):
    return {call.args[1]: call.args[0] for call in bot.add_listener.call_args_list}


def warnings(logger):
    return " ".join(str(c) for c in logger.warning.call_args_list)


# Handlers record what they got on the bot mock (bot.seen).
REACTION_ADD = """
class OnReactionAdd:
    def __init__(self, reaction, user, bot):
        self.bot = bot
        self.args = (reaction, user, bot)

    async def main(self):
        self.bot.seen.append(self.args)
"""


def test_class_name_for():
    assert class_name_for("reaction_add") == "OnReactionAdd"
    assert class_name_for("raw_reaction_clear_emoji") == "OnRawReactionClearEmoji"
    assert class_name_for("ready") == "OnReady"


def test_catalog_matches_every_core_event_file():
    catalog = json.loads((REPO / "core" / "events.json").read_text(encoding="utf-8"))["events"]
    assert len(catalog) > 100
    for file in (REPO / "events").glob("on_*.py"):
        assert file.stem[3:] in catalog, f"{file.name} is not in core/events.json"


async def test_registers_and_passes_event_args_then_bot(bot_root):
    write_event(bot_root, "reaction_add", REACTION_ADD)
    loader, bot, _ = make_loader(bot_root)

    bot.seen = []
    assert loader.register() == ["reaction_add"]
    listener = listeners(bot)["on_reaction_add"]
    assert listener.__name__ == "on_reaction_add"

    await listener("reaction", "user")
    await listener("reaction2", "user2")
    assert bot.seen == [("reaction", "user", bot), ("reaction2", "user2", bot)]


async def test_plain_main_also_works(bot_root):
    write_event(
        bot_root,
        "member_update",
        "class OnMemberUpdate:\n"
        "    def __init__(self, before, after, bot):\n"
        "        self.bot, self.args = bot, (before, after)\n"
        "    def main(self):\n"
        "        self.bot.seen.append(self.args)\n",
    )
    loader, bot, _ = make_loader(bot_root)
    bot.seen = []
    loader.register()

    await listeners(bot)["on_member_update"]("b", "a")
    assert bot.seen == [("b", "a")]


def test_core_handled_events_are_skipped(bot_root):
    for event in ("message", "member_join", "guild_join", "member_ban"):
        write_event(bot_root, event, "class X: pass\n")
    loader, bot, _ = make_loader(bot_root)

    assert loader.register() == []
    bot.add_listener.assert_not_called()


def test_warns_when_intent_is_off(bot_root):
    write_event(bot_root, "reaction_add", REACTION_ADD)
    intents = discord.Intents.default()
    intents.reactions = False
    loader, bot, logger = make_loader(bot_root, intents)

    loader.register()
    assert "on_reaction_add" in listeners(bot)  # still registered
    assert "guild_reactions or dm_reactions" in warnings(logger)


def test_no_intent_warning_when_one_of_them_is_on(bot_root):
    write_event(bot_root, "reaction_add", REACTION_ADD)
    intents = discord.Intents.none()
    intents.guild_reactions = True
    loader, _, logger = make_loader(bot_root, intents)

    loader.register()
    assert "intent" not in warnings(logger)


def test_warns_about_debug_events(bot_root):
    write_event(
        bot_root,
        "socket_raw_receive",
        "class OnSocketRawReceive:\n    def __init__(self, msg, bot): pass\n    async def main(self): pass\n",
    )
    loader, _, logger = make_loader(bot_root)
    loader.register()
    assert "enable_debug_events" in warnings(logger)


def test_unknown_event_is_registered_with_warning(bot_root):
    write_event(
        bot_root,
        "reaction_ad",
        "class OnReactionAd:\n    def __init__(self, *a): pass\n    async def main(self): pass\n",
    )
    loader, bot, logger = make_loader(bot_root)

    assert loader.register() == ["reaction_ad"]
    assert "not a discord.py event" in warnings(logger)


def test_missing_class_or_broken_file_is_skipped(bot_root):
    write_event(bot_root, "typing", "class Wrong: pass\n")
    write_event(bot_root, "invite_create", "this is not python(\n")
    loader, bot, logger = make_loader(bot_root)

    assert loader.register() == []
    errors = " ".join(str(c) for c in logger.error.call_args_list)
    assert "no class OnTyping" in errors and "on_invite_create.py" in errors


async def test_handler_errors_are_logged_not_raised(bot_root):
    write_event(
        bot_root,
        "thread_create",
        "class OnThreadCreate:\n"
        "    def __init__(self, thread, bot): pass\n"
        "    async def main(self): raise RuntimeError('boom')\n",
    )
    loader, bot, logger = make_loader(bot_root)
    loader.register()

    await listeners(bot)["on_thread_create"]("thread")
    assert "boom" in str(logger.error.call_args)


def test_missing_catalog_still_registers(bot_root):
    (bot_root / "core" / "events.json").unlink()
    write_event(bot_root, "reaction_add", REACTION_ADD)
    loader, bot, logger = make_loader(bot_root)

    assert loader.register() == ["reaction_add"]
    assert "unable to read" in warnings(logger)
