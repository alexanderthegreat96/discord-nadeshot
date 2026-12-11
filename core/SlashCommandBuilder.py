"""
SlashCommandBuilder

Builds discord.py application (slash) commands from ``config/commands.json``.

Design rule: the slash layer is a *thin front-end only*. It never runs command
logic itself. Every slash invocation is converted back into the exact token
string a prefix user would have typed (``/my first-command name bob``) and
handed to ``Bot.execute_command``. That means validation, authorization,
middlewares, cooldowns, logging and error handling are the same code path for
``!my first-command`` and ``/my first-command``.

Config keys read by this builder (all optional unless stated):

    Leaf command:
        "slashCommand": true          -> expose this command as a slash command
        "prefixCommand": false        -> (enforced in Bot) disable the prefix form
        "arguments": {...}            -> become typed slash options
        "slashValue": {"name": "target", "description": "...", "required": true}
                                      -> a positional value typed straight after
                                         the command words, e.g. "/dth kill bob"
                                         (commands read it as input_arguments["kill"]).
                                         A list declares several positional values in
                                         order; "accepts" turns one into a choice list;
                                         "type": "channel" shows a #channel picker and
                                         passes the channel's numeric ID.
        "slashArguments": {...}       -> extra slash-only options, same format as
                                         "arguments". They are typed into the command
                                         line but NOT declared to the parser, so they
                                         behave exactly like a prefix user typing an
                                         undeclared key (e.g. "--use-ai").

    Root entry (top-level command or group), Discord-side restrictions:
        "slashGuildOnly": true        -> hide in DMs (default: true)
        "slashDefaultPermissions": ["manage_guild", ...]
                                      -> Discord only shows the command to members
                                         with these permissions. Server admins can
                                         override this, so the authorization classes
                                         remain the source of truth.
        "description": "..."          -> group description shown in Discord
"""

from __future__ import annotations

import inspect
import re
from dataclasses import dataclass, field
from typing import Any, Awaitable, Callable, Dict, List, Optional, Union

import discord
from discord import app_commands

# Discord limits
NAME_RE = re.compile(r"^[-_\w]{1,32}$")
MAX_CHILDREN = 25
MAX_OPTIONS = 25
MAX_ROOT_COMMANDS = 100
MAX_DESCRIPTION = 100
MAX_CHOICES = 25
MAX_STRING_LENGTH = 6000

TRUE_VALUES = (True, "true")

# (interaction, top-level config key, root token, tokens after the root)
SlashDispatcher = Callable[[discord.Interaction, str, str, List[str]], Awaitable[None]]


@dataclass
class SlashOption:
    arg_key: str  # original key in config (what the parser expects); "" for the positional value
    name: str  # name shown in Discord
    py_name: str  # python-safe parameter name used in the callback
    kind: str  # flag | string | integer | float | boolean | choice | positional
    required: bool
    description: str
    min_length: Optional[int] = None
    max_length: Optional[int] = None
    choices: List[str] = field(default_factory=list)
    value_type: str = "string"  # positional only: "string" or "channel"

    def annotation(self) -> Any:
        if self.value_type == "channel":
            # Discord shows a channel picker; announcement channels are
            # TextChannels in discord.py too.
            return discord.TextChannel
        if self.kind in ("flag", "boolean"):
            return bool
        if self.kind == "integer":
            return int
        if self.kind == "float":
            return float
        if self.kind in ("string", "positional") and (
            self.min_length is not None or self.max_length is not None
        ):
            return app_commands.Range[str, self.min_length, self.max_length]
        return str


@dataclass
class SlashCommandSpec:
    top_key: str  # top-level key in commands.json (used for global middlewares)
    leaf_key: str
    path: List[str]  # e.g. ["my", "first-command"]
    description: str
    options: List[SlashOption]


def _truncate(text: str, limit: int = MAX_DESCRIPTION) -> str:
    text = (text or "").strip() or "No description"
    return text if len(text) <= limit else text[: limit - 1] + "…"


def _is_true(value: Any) -> bool:
    return value in TRUE_VALUES


class SlashCommandBuilder:
    """
    Turns the commands config into app command objects.

    Invalid entries are skipped and reported in ``self.errors`` rather than
    raising, so one bad command can't stop the bot from booting.
    """

    def __init__(self, commands_config: Dict[str, Any], prefixes: List[str] = None):
        self.commands_config: Dict[str, Any] = commands_config or {}
        self.prefixes: List[str] = prefixes or ["!", ".", "?", "/", ">"]
        self.errors: List[str] = []

    # ------------------------------------------------------------------
    # Spec collection (pure, no discord objects)
    # ------------------------------------------------------------------

    def syntax_to_path(self, syntax: str) -> List[str]:
        syntax = (syntax or "").strip().lower()
        for prefix in self.prefixes:
            if syntax.startswith(prefix):
                syntax = syntax[len(prefix) :]
                break
        return syntax.split()

    def collect_specs(self) -> List[SlashCommandSpec]:
        specs: List[SlashCommandSpec] = []
        for top_key, top_data in self.commands_config.items():
            if not isinstance(top_data, dict):
                continue
            if top_data.get("commands"):
                for leaf_key, leaf_data in top_data["commands"].items():
                    if isinstance(leaf_data, dict) and _is_true(
                        leaf_data.get("slashCommand")
                    ):
                        spec = self._make_spec(top_key, leaf_key, leaf_data)
                        if spec:
                            specs.append(spec)
            elif _is_true(top_data.get("slashCommand")):
                spec = self._make_spec(top_key, top_key, top_data)
                if spec:
                    specs.append(spec)
        return specs

    def _make_spec(
        self, top_key: str, leaf_key: str, data: Dict[str, Any]
    ) -> Optional[SlashCommandSpec]:
        path = self.syntax_to_path(data.get("syntax", ""))
        if not 1 <= len(path) <= 3:
            self.errors.append(
                f"[{leaf_key}] slash syntax must have 1-3 words, got '{data.get('syntax')}'."
            )
            return None
        for token in path:
            if not NAME_RE.match(token):
                self.errors.append(
                    f"[{leaf_key}] '{token}' is not a valid slash command name "
                    "(lowercase letters, digits, '-' or '_', max 32 chars)."
                )
                return None

        arguments = dict(data.get("arguments") or {})
        slash_only = data.get("slashArguments") or {}
        overlap = set(arguments) & set(slash_only)
        if overlap:
            self.errors.append(
                f"[{leaf_key}] {sorted(overlap)} are in both arguments and slashArguments."
            )
            return None
        arguments.update(slash_only)

        options = self._make_options(leaf_key, arguments)
        if options is None:
            return None

        value_cfg = data.get("slashValue")
        # {} or true means "one positional value with default settings";
        # a list declares several positional values in typing order.
        if value_cfg is not None and value_cfg not in (False, "false"):
            value_cfgs = value_cfg if isinstance(value_cfg, list) else [value_cfg]
            positionals: List[SlashOption] = []
            for index, cfg in enumerate(value_cfgs):
                positional = self._make_positional(
                    leaf_key, cfg, options + positionals, index
                )
                if positional is None:
                    return None
                positionals.append(positional)
            options = positionals + options

        return SlashCommandSpec(
            top_key=top_key,
            leaf_key=leaf_key,
            path=path,
            description=_truncate(data.get("description", "")),
            options=options,
        )

    def _make_positional(
        self, leaf_key: str, cfg: Any, options: List[SlashOption], index: int = 0
    ) -> Optional[SlashOption]:
        cfg = cfg if isinstance(cfg, dict) else {}
        name = str(cfg.get("name", "value" if index == 0 else f"value{index + 1}")).lower()
        if not NAME_RE.match(name):
            self.errors.append(f"[{leaf_key}] slashValue name '{name}' is not valid.")
            return None
        if any(o.name == name for o in options):
            self.errors.append(
                f"[{leaf_key}] slashValue name '{name}' collides with an argument."
            )
            return None
        if len(options) >= MAX_OPTIONS:
            self.errors.append(
                f"[{leaf_key}] slashValue would exceed Discord's {MAX_OPTIONS} options."
            )
            return None
        value_type = str(cfg.get("type", "string")).lower()
        if value_type not in ("string", "channel"):
            self.errors.append(
                f"[{leaf_key}] slashValue '{name}' type must be 'string' or 'channel'."
            )
            return None
        accepts = [str(a) for a in cfg.get("accepts", []) or []]
        if value_type == "channel" and accepts:
            self.errors.append(
                f"[{leaf_key}] slashValue '{name}' can't combine type 'channel' with accepts."
            )
            return None
        if len(accepts) > MAX_CHOICES:
            self.errors.append(
                f"[{leaf_key}] slashValue '{name}' has more than {MAX_CHOICES} choices."
            )
            return None
        max_len = cfg.get("maxLength") if value_type == "string" else None
        return SlashOption(
            value_type=value_type,
            arg_key="",
            name=name,
            py_name="opt_value" if index == 0 else f"opt_value_{index}",
            kind="positional",
            required=_is_true(cfg.get("required", True)),
            description=_truncate(cfg.get("description") or "Value for this command"),
            max_length=min(max(max_len, 1), MAX_STRING_LENGTH) if isinstance(max_len, int) else None,
            choices=accepts,
        )

    def _make_options(
        self, leaf_key: str, arguments: Dict[str, Any]
    ) -> Optional[List[SlashOption]]:
        if len(arguments) > MAX_OPTIONS:
            self.errors.append(
                f"[{leaf_key}] has {len(arguments)} arguments; Discord allows {MAX_OPTIONS}."
            )
            return None

        options: List[SlashOption] = []
        seen: set = set()
        for index, (arg_key, cfg) in enumerate(arguments.items()):
            cfg = cfg or {}
            # "slashName" only changes the label shown in Discord; the parser
            # still receives the original key.
            label = cfg.get("slashName") or str(arg_key)
            name = re.sub(r"[^-_\w]", "_", str(label).lower().lstrip("-"))[:32]
            if not name or not NAME_RE.match(name):
                self.errors.append(
                    f"[{leaf_key}] argument '{arg_key}' can't be used as a slash option name."
                )
                return None
            if name in seen:
                self.errors.append(
                    f"[{leaf_key}] arguments collide on slash option name '{name}'."
                )
                return None
            seen.add(name)

            arg_type = cfg.get("type", "string")
            accepts = [str(a) for a in cfg.get("accepts", []) or []]
            if not _is_true(cfg.get("hasValue", False)):
                kind = "flag"
            elif arg_type == "array" and accepts and len(accepts) <= MAX_CHOICES:
                kind = "choice"
            elif arg_type in ("integer", "float", "boolean"):
                kind = arg_type
            else:
                kind = "string"

            min_len = cfg.get("minLength")
            max_len = cfg.get("maxLength")
            if kind == "string":
                min_len = min(max(int(min_len), 0), MAX_STRING_LENGTH) if isinstance(min_len, int) else None
                max_len = min(max(int(max_len), 1), MAX_STRING_LENGTH) if isinstance(max_len, int) else None
            else:
                min_len = max_len = None

            default_desc = (
                "Include this flag" if kind == "flag" else f"{arg_key} ({arg_type})"
            )
            options.append(
                SlashOption(
                    arg_key=str(arg_key),
                    name=name,
                    py_name=f"opt_{index}",
                    kind=kind,
                    required=_is_true(cfg.get("required", False)),
                    description=_truncate(cfg.get("description") or default_desc),
                    min_length=min_len,
                    max_length=max_len,
                    choices=accepts if kind == "choice" else [],
                )
            )
        return options

    # ------------------------------------------------------------------
    # Option values -> parser tokens
    # ------------------------------------------------------------------

    @staticmethod
    def sanitize_value(value: Any) -> Optional[str]:
        """
        Turns one option value into exactly one parser token.

        A multi-word value is written exactly like a prefix user would type
        it: "[two words]". The parser turns that into one token
        ("two_words"), and commands that look for "[" in their raw args
        restore the spaces, so they behave the same for prefix and slash.
        Any brackets inside the value are stripped first, so a value can never
        close the bracket early and smuggle in additional arguments.
        """
        if value is None:
            return None
        if isinstance(value, bool):
            return "true" if value else "false"
        text = str(value).replace("[", "").replace("]", "")
        words = text.split()
        if not words:
            return None
        if len(words) == 1:
            return words[0]
        return "[" + " ".join(words) + "]"

    def options_to_tokens(
        self, spec: SlashCommandSpec, values: Dict[str, Any]
    ) -> List[str]:
        """
        Rebuilds the typed command: positional values first, then
        "key value" pairs, then flags. Flags go last because the parser pairs
        an undeclared key with the next token, so "help --use-ai name bob"
        would read "--use-ai" as help's value.
        """
        positional: List[str] = []
        pairs: List[str] = []
        flags: List[str] = []
        for option in spec.options:
            value = values.get(option.py_name)
            if option.kind == "flag":
                if value:
                    flags.append(option.arg_key)
                continue
            if option.value_type == "channel" and value is not None:
                # a picked #channel is passed as its numeric ID, which is what
                # a command reading a channel value expects
                value = getattr(value, "id", value)
            token = self.sanitize_value(value)
            if token is None:
                continue  # parser will report it if the argument was required
            # split like discord.py splits a typed message: "[two", "words]"
            if option.kind == "positional":
                positional.extend(token.split(" "))
            else:
                pairs.append(option.arg_key)
                pairs.extend(token.split(" "))
        return positional + pairs + flags

    # ------------------------------------------------------------------
    # discord.py objects
    # ------------------------------------------------------------------

    def _make_callback(
        self, spec: SlashCommandSpec, dispatcher: SlashDispatcher
    ) -> Callable[..., Awaitable[None]]:
        builder = self

        async def callback(interaction: discord.Interaction, **values: Any) -> None:
            tokens = builder.options_to_tokens(spec, values)
            await dispatcher(interaction, spec.top_key, spec.path[0], spec.path[1:] + tokens)

        params = [
            inspect.Parameter(
                "interaction",
                inspect.Parameter.POSITIONAL_OR_KEYWORD,
                annotation=discord.Interaction,
            )
        ]
        for option in spec.options:
            params.append(
                inspect.Parameter(
                    option.py_name,
                    inspect.Parameter.KEYWORD_ONLY,
                    annotation=option.annotation(),
                    default=inspect.Parameter.empty if option.required else None,
                )
            )
        callback.__signature__ = inspect.Signature(params)  # type: ignore[attr-defined]
        # discord.py treats a callback whose __qualname__ differs from its
        # __name__ as a class method (expects `self`), so keep them equal.
        callback.__name__ = callback.__qualname__ = (
            f"slash_{'_'.join(spec.path)}".replace("-", "_")
        )

        if spec.options:
            callback = app_commands.rename(
                **{o.py_name: o.name for o in spec.options}
            )(callback)
            callback = app_commands.describe(
                **{o.py_name: o.description for o in spec.options}
            )(callback)
            choices = {
                o.py_name: [app_commands.Choice(name=c[:100], value=c[:100]) for c in o.choices]
                for o in spec.options
                if o.choices
            }
            if choices:
                callback = app_commands.choices(**choices)(callback)
        return callback

    def _root_restrictions(self, top_key: str) -> Dict[str, Any]:
        data = self.commands_config.get(top_key, {}) or {}
        guild_only = data.get("slashGuildOnly", True)
        perms: Dict[str, bool] = {}
        for perm in data.get("slashDefaultPermissions", []) or []:
            if perm in discord.Permissions.VALID_FLAGS:
                perms[perm] = True
            else:
                self.errors.append(
                    f"[{top_key}] unknown permission '{perm}' in slashDefaultPermissions."
                )
        return {
            "guild_only": _is_true(guild_only),
            "default_permissions": discord.Permissions(**perms) if perms else None,
            "description": _truncate(data.get("description") or f"{top_key} commands"),
        }

    def build(
        self, dispatcher: SlashDispatcher
    ) -> List[Union[app_commands.Command, app_commands.Group]]:
        """Returns root-level commands/groups ready for ``bot.tree.add_command``."""
        roots: Dict[str, Union[app_commands.Command, app_commands.Group]] = {}

        for spec in self.collect_specs():
            try:
                self._attach(spec, dispatcher, roots)
            except Exception as e:  # discord.py validation errors, limits, ...
                self.errors.append(f"[{spec.leaf_key}] could not be registered: {e}")

        if len(roots) > MAX_ROOT_COMMANDS:
            self.errors.append(
                f"{len(roots)} root slash commands; Discord allows {MAX_ROOT_COMMANDS}. "
                "Extra commands were dropped."
            )
        return list(roots.values())[:MAX_ROOT_COMMANDS]

    def _attach(
        self,
        spec: SlashCommandSpec,
        dispatcher: SlashDispatcher,
        roots: Dict[str, Union[app_commands.Command, app_commands.Group]],
    ) -> None:
        callback = self._make_callback(spec, dispatcher)
        restrictions = self._root_restrictions(spec.top_key)
        command = app_commands.Command(
            name=spec.path[-1], description=spec.description, callback=callback
        )

        root_name = spec.path[0]
        if len(spec.path) == 1:
            if root_name in roots:
                raise ValueError(f"'/{root_name}' is already registered.")
            if restrictions["guild_only"]:
                command = app_commands.guild_only()(command)
            if restrictions["default_permissions"] is not None:
                command.default_permissions = restrictions["default_permissions"]
            roots[root_name] = command
            return

        root = roots.get(root_name)
        if root is None:
            root = app_commands.Group(
                name=root_name,
                description=restrictions["description"],
                guild_only=restrictions["guild_only"],
                default_permissions=restrictions["default_permissions"],
            )
            roots[root_name] = root
        elif not isinstance(root, app_commands.Group):
            raise ValueError(f"'/{root_name}' is both a command and a group.")

        parent: app_commands.Group = root
        if len(spec.path) == 3:
            sub_name = spec.path[1]
            sub = parent.get_command(sub_name)
            if sub is None:
                sub = app_commands.Group(
                    name=sub_name, description=_truncate(f"{sub_name} commands")
                )
                parent.add_command(sub)
            elif not isinstance(sub, app_commands.Group):
                raise ValueError(f"'/{root_name} {sub_name}' is both a command and a group.")
            parent = sub

        if parent.get_command(command.name) is not None:
            raise ValueError(f"'/{' '.join(spec.path)}' is already registered.")
        parent.add_command(command)  # raises past 25 children
