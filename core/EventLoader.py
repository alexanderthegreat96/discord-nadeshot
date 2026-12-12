"""
Registers every events/on_<name>.py file as a discord.py event listener.

Drop a file in events/ and it runs, for any event discord.py dispatches:

    events/on_reaction_add.py

        class OnReactionAdd:
            def __init__(self, reaction, user, bot): ...
            async def main(self): ...

The class name is the file name in CamelCase. It is built with the event's
arguments followed by the bot, then main() is awaited. core/events.json lists
every event, its arguments and the intents it needs (`cli generate-event`
writes the right constructor for you).

Events the core already wires itself (message, message_edit, message_delete,
member_join, member_remove, member_ban, member_unban, guild_join) are skipped
here: the core adds its own filtering or arguments to them.

Listeners are added with bot.add_listener, so they run next to the core's own
handlers (on_ready, on_message, on_command_error) instead of replacing them.
"""

import inspect
import json
import os
import traceback
from typing import Any, Callable, Dict, List, Optional

import discord
from from_root import from_root


def class_name_for(event: str) -> str:
    """reaction_add -> OnReactionAdd"""
    return "On" + "".join(part.capitalize() for part in event.split("_") if part)


class EventLoader:
    def __init__(
        self,
        bot: Any,
        path_import: Callable[[str], Any],
        logger: Any,
        events_dir: str = "events",
        catalog_path: str = "core/events.json",
    ) -> None:
        self.bot = bot
        self.path_import = path_import
        self.logger = logger
        self.events_dir = events_dir
        self.catalog: Dict[str, dict] = self._load_catalog(catalog_path)

    def _load_catalog(self, catalog_path: str) -> Dict[str, dict]:
        try:
            with open(from_root(catalog_path), encoding="utf-8") as f:
                return json.load(f).get("events", {})
        except Exception as e:
            self.logger.warning(
                f"Events: unable to read {catalog_path} ({e}); event names and intents are not checked."
            )
            return {}

    def discover(self) -> List[str]:
        """Event names (without on_) of every events/on_*.py file, sorted."""
        folder = from_root(self.events_dir)
        if not os.path.isdir(folder):
            return []
        names = []
        for file in sorted(os.listdir(folder)):
            if file.startswith("on_") and file.endswith(".py"):
                names.append(file[len("on_"):-len(".py")])
        return names

    def register(self) -> List[str]:
        """Adds a listener for every event file the core doesn't handle. Returns their names."""
        registered: List[str] = []
        for event in self.discover():
            info: Optional[dict] = self.catalog.get(event)
            if info and info.get("handled_by_core"):
                continue  # wired in core/Bot.py with its own arguments

            if self.catalog and info is None:
                self.logger.warning(
                    f"Events: on_{event}.py is not a discord.py event; it only runs if "
                    f"something calls bot.dispatch('{event}')."
                )

            handler_class = self._load_class(event)
            if handler_class is None:
                continue

            if info:
                self._check_requirements(event, info)

            self.bot.add_listener(self._make_listener(event, handler_class), f"on_{event}")
            registered.append(event)
            self.logger.success(f"Hooked Event: on_{event}")
        return registered

    def _load_class(self, event: str) -> Optional[type]:
        rel = f"{self.events_dir}/on_{event}.py"
        name = class_name_for(event)
        try:
            module = self.path_import(rel)
        except Exception as e:
            self.logger.error(f"Events: unable to import {rel}: {e}")
            return None
        handler_class = getattr(module, name, None)
        if handler_class is None:
            self.logger.error(f"Events: {rel} has no class {name}; skipped.")
        return handler_class

    def _check_requirements(self, event: str, info: dict) -> None:
        intents: discord.Intents = getattr(self.bot, "intents", None)
        needed: List[str] = info.get("intents", [])
        if needed and intents is not None and not any(getattr(intents, flag, False) for flag in needed):
            self.logger.warning(
                f"Events: on_{event}.py needs the {' or '.join(needed)} intent, which is off; "
                "it won't run. Add it to INTENTS in .env."
            )
        note = info.get("note", "")
        if "enable_debug_events" in note and not getattr(self.bot, "_enable_debug_events", False):
            self.logger.warning(
                f"Events: on_{event}.py only runs when the client is created with enable_debug_events=True."
            )

    def _make_listener(self, event: str, handler_class: type) -> Callable:
        bot = self.bot
        logger = self.logger

        async def listener(*args: Any) -> None:
            try:
                result = handler_class(*args, bot).main()
                if inspect.isawaitable(result):
                    await result
            except Exception as e:
                logger.error(f"Event on_{event} failed: {e}\n{traceback.format_exc()}")

        listener.__name__ = f"on_{event}"
        return listener
