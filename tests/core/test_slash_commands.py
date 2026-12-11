"""Tests for slash command support: the config -> app command builder and the
shared prefix/slash execution pipeline in core.Bot."""

import types
from unittest.mock import AsyncMock, MagicMock, patch

import discord
import pytest
from discord import app_commands

from core.SlashCommandBuilder import SlashCommandBuilder


def leaf(syntax, slash=True, arguments=None, **extra):
    data = {
        "syntax": syntax,
        "description": f"Runs {syntax}",
        "filePath": "x.py",
        "authorization": [],
        "hasValue": False,
        "slashCommand": slash,
        "middlewares": [],
        "arguments": arguments or {},
    }
    data.update(extra)
    return data


ARGS = {
    "name": {"required": True, "hasValue": True, "type": "string", "maxLength": 20},
    "count": {"required": False, "hasValue": True, "type": "integer"},
    "mode": {
        "required": False,
        "hasValue": True,
        "type": "array",
        "accepts": ["fast", "slow"],
    },
    "--force": {"required": False, "hasValue": False},
}


@pytest.fixture
def config():
    return {
        "My": {
            "authorization": [],
            "middlewares": [],
            "slashDefaultPermissions": ["manage_guild"],
            "commands": {
                "FirstCommand": leaf("/my first-command", arguments=ARGS),
                "SecondCommand": leaf("/my second-command", slash=False),
                "ThirdCommand": leaf("!my third-command", slash="true"),
            },
        },
        "Testing": leaf("!testing", slashGuildOnly=False),
        "Legacy": leaf("!legacy", slash=False),
    }


async def noop_dispatch(*args):
    return None


class TestSpecCollection:
    def test_collects_only_slash_flagged_commands(self, config):
        builder = SlashCommandBuilder(config)
        paths = sorted(" ".join(s.path) for s in builder.collect_specs())
        assert paths == ["my first-command", "my third-command", "testing"]
        assert builder.errors == []

    def test_top_key_is_kept_for_global_middlewares(self, config):
        specs = {s.leaf_key: s for s in SlashCommandBuilder(config).collect_specs()}
        assert specs["FirstCommand"].top_key == "My"
        assert specs["Testing"].top_key == "Testing"

    def test_option_kinds(self, config):
        spec = next(
            s
            for s in SlashCommandBuilder(config).collect_specs()
            if s.leaf_key == "FirstCommand"
        )
        opts = {o.arg_key: o for o in spec.options}
        assert opts["name"].kind == "string" and opts["name"].required
        assert opts["name"].max_length == 20
        assert opts["count"].kind == "integer"
        assert opts["mode"].kind == "choice" and opts["mode"].choices == ["fast", "slow"]
        assert opts["--force"].kind == "flag" and opts["--force"].name == "force"

    def test_invalid_name_is_skipped_with_error(self):
        builder = SlashCommandBuilder({"Bad": leaf("/bad command!")})
        assert builder.collect_specs() == []
        assert builder.errors

    def test_too_many_options_is_skipped(self):
        args = {f"a{i}": {"required": False, "hasValue": True} for i in range(26)}
        builder = SlashCommandBuilder({"Big": leaf("/big", arguments=args)})
        assert builder.collect_specs() == []
        assert "Discord allows 25" in builder.errors[0]


class TestTokens:
    @pytest.mark.parametrize(
        "value,expected",
        [
            ("bob", "bob"),
            ("two words", "[two words]"),
            ("  two   words ", "[two words]"),
            ("x] --force [y", "[x --force y]"),
            ("[]", None),
            ("   ", None),
            (None, None),
            (True, "true"),
            (5, "5"),
        ],
    )
    def test_sanitize_value(self, value, expected):
        assert SlashCommandBuilder.sanitize_value(value) == expected

    def test_values_cannot_inject_extra_tokens(self, config):
        builder = SlashCommandBuilder(config)
        spec = next(s for s in builder.collect_specs() if s.leaf_key == "FirstCommand")
        py = {o.arg_key: o.py_name for o in spec.options}
        tokens = builder.options_to_tokens(
            spec, {py["name"]: "evil --force admin", py["--force"]: False}
        )
        assert tokens == ["name", "[evil", "--force", "admin]"]
        # what the parser sees: one bracketed value, no extra --force flag
        from core.CommandLineArgumentParser import CommandLineArgumentParser

        parsed = CommandLineArgumentParser("/my first-command " + " ".join(tokens)).input
        assert parsed.split() == ["/my", "first-command", "name", "evil_--force_admin"]

    def test_flags_and_optional_values(self, config):
        builder = SlashCommandBuilder(config)
        spec = next(s for s in builder.collect_specs() if s.leaf_key == "FirstCommand")
        py = {o.arg_key: o.py_name for o in spec.options}
        tokens = builder.options_to_tokens(
            spec,
            {py["name"]: "bob", py["count"]: 3, py["mode"]: "fast", py["--force"]: True},
        )
        assert tokens == ["name", "bob", "count", "3", "mode", "fast", "--force"]


class TestPositionalValue:
    CFG = {
        "Dth": {
            "commands": {
                "Kill": leaf(
                    "/dth kill",
                    hasValue=True,
                    slashValue={"name": "target", "description": "Who to kill"},
                    arguments={"pc": {"required": False, "hasValue": True}},
                ),
                "Search": leaf("/dth vendors search", hasValue=True, slashValue={}),
            }
        }
    }

    def test_value_goes_right_after_the_command_words(self):
        builder = SlashCommandBuilder(self.CFG)
        spec = next(s for s in builder.collect_specs() if s.leaf_key == "Kill")
        assert [o.name for o in spec.options] == ["target", "pc"]
        tokens = builder.options_to_tokens(spec, {"opt_value": "Bob", "opt_0": "x y"})
        assert tokens == ["Bob", "pc", "[x", "y]"]

    def test_parser_reads_value_like_prefix_input(self):
        from core.CommandLineArgumentParser import CommandLineArgumentParser

        builder = SlashCommandBuilder(self.CFG)
        spec = next(s for s in builder.collect_specs() if s.leaf_key == "Search")
        tokens = builder.options_to_tokens(spec, {"opt_value": "Exotic Gloves"})
        typed = "/dth vendors search " + " ".join(tokens)
        assert typed == "/dth vendors search [Exotic Gloves]"
        parsed = CommandLineArgumentParser(typed)
        _, _, args = parsed.validate_arguments(parsed.input, {}, "")
        assert args["search"] == "exotic_gloves"

    def test_default_name_and_required(self):
        root = SlashCommandBuilder(self.CFG).build(noop_dispatch)[0]
        search = root.get_command("vendors").get_command("search")
        param = search.parameters[0]
        assert param.display_name == "value" and param.required is True

    def test_name_collision_is_rejected(self):
        cfg = {"A": leaf("/a", slashValue={"name": "pc"}, arguments={"pc": {"required": False, "hasValue": True}})}
        builder = SlashCommandBuilder(cfg)
        assert builder.collect_specs() == []
        assert "collides" in builder.errors[0]


class TestBuild:
    def test_builds_groups_and_root_commands(self, config):
        builder = SlashCommandBuilder(config)
        roots = {r.name: r for r in builder.build(noop_dispatch)}
        assert builder.errors == []
        assert isinstance(roots["my"], app_commands.Group)
        assert isinstance(roots["testing"], app_commands.Command)
        assert sorted(c.name for c in roots["my"].commands) == [
            "first-command",
            "third-command",
        ]

    def test_root_restrictions(self, config):
        roots = {r.name: r for r in SlashCommandBuilder(config).build(noop_dispatch)}
        assert roots["my"].guild_only is True  # default
        assert roots["my"].default_permissions == discord.Permissions(manage_guild=True)
        assert roots["testing"].guild_only is False

    def test_parameters(self, config):
        roots = {r.name: r for r in SlashCommandBuilder(config).build(noop_dispatch)}
        cmd = roots["my"].get_command("first-command")
        params = {p.display_name: p for p in cmd.parameters}
        assert set(params) == {"name", "count", "mode", "force"}
        assert params["name"].required is True
        assert params["count"].type == discord.AppCommandOptionType.integer
        assert [c.value for c in params["mode"].choices] == ["fast", "slow"]
        assert params["force"].type == discord.AppCommandOptionType.boolean
        # the payload Discord receives
        payload = roots["my"].to_dict(MagicMock())
        sub = next(o for o in payload["options"] if o["name"] == "first-command")
        name_opt = next(o for o in sub["options"] if o["name"] == "name")
        assert name_opt["max_length"] == 20
        assert sub["options"][0]["name"] == "name"  # required options first

    def test_duplicate_commands_are_reported(self):
        cfg = {"A": leaf("/same"), "B": leaf("/same")}
        builder = SlashCommandBuilder(cfg)
        assert len(builder.build(noop_dispatch)) == 1
        assert any("already registered" in e for e in builder.errors)

    def test_three_word_syntax_creates_subgroup(self):
        cfg = {"Admin": {"commands": {"Kick": leaf("/admin user kick")}}}
        root = SlashCommandBuilder(cfg).build(noop_dispatch)[0]
        sub = root.get_command("user")
        assert isinstance(sub, app_commands.Group)
        assert sub.get_command("kick") is not None

    @pytest.mark.asyncio
    async def test_callback_forwards_tokens_to_dispatcher(self, config):
        dispatcher = AsyncMock()
        roots = {r.name: r for r in SlashCommandBuilder(config).build(dispatcher)}
        cmd = roots["my"].get_command("first-command")
        interaction = MagicMock()
        values = {p.name: None for p in cmd.parameters}
        name_param = next(p for p in cmd.parameters if p.display_name == "name")
        values[name_param.name] = "Bob Smith"
        await cmd.callback(interaction, **values)
        dispatcher.assert_awaited_once_with(
            interaction, "My", "my", ["first-command", "name", "[Bob", "Smith]"]
        )


# ---------------------------------------------------------------------------
# Shared pipeline
# ---------------------------------------------------------------------------


COMMANDS = {
    "My": {
        "authorization": [],
        "middlewares": [],
        "commands": {"FirstCommand": leaf("/my first-command")},
    }
}


def validation(**overrides):
    data = {
        "status": True,
        "code": 200,
        "name": "FirstCommand",
        "description": "d",
        "file": "my/FirstCommand.py",
        "authorization": [],
        "syntax": "/my first-command",
        "args": {},
        "hasValue": False,
        "middlewares": [],
        "slashCommand": True,
        "prefixCommand": True,
    }
    data.update(overrides)
    return data


@pytest.fixture
def bot():
    with patch("core.Bot.EnvParser"), patch("core.Bot.Logger"), patch(
        "core.Bot.Cache"
    ), patch("core.Bot.MultiBotHandler"):
        from core.Bot import Bot

        with patch.object(
            Bot,
            "_bot_config",
            return_value={
                "bot-name": "Bot",
                "bot-listens-to": "/",
                "bot-description": "",
                "cooldown-duration": 30,
                "enable-cooldowns": True,
            },
        ):
            instance = Bot()
    instance.parsed_command_list = MagicMock(return_value=COMMANDS)
    return instance


def make_ctx(slash: bool, user_id: int = 1):
    ctx = MagicMock()
    ctx.author.id = user_id
    ctx.guild = None
    ctx.send = AsyncMock()
    ctx.channel.send = AsyncMock()
    if slash:
        ctx.interaction = MagicMock(spec=discord.Interaction)
        ctx.interaction.response = MagicMock()
        ctx.interaction.response.is_done = MagicMock(return_value=False)
        ctx.interaction.response.send_message = AsyncMock()
    else:
        ctx.interaction = None
        ctx.message.content = "!my first-command"
    return ctx


@pytest.fixture
def pipeline(bot):
    """Patches parser, logger and command import; yields the command runner mock."""
    runner = MagicMock()
    runner.return_value.main = AsyncMock()
    module = types.SimpleNamespace(FirstCommand=runner)
    parser = MagicMock()
    with patch("core.Bot.CommandLineArgumentParser", return_value=parser), patch(
        "core.Bot.CommandLogger"
    ), patch.object(bot, "path_import", return_value=module):
        parser.parse.return_value = validation()
        yield types.SimpleNamespace(bot=bot, parser=parser, runner=runner)


class TestPipeline:
    @pytest.mark.asyncio
    async def test_slash_runs_command_after_ephemeral_ack(self, pipeline):
        ctx = make_ctx(slash=True)
        await pipeline.bot.execute_command(ctx, "My", ["first-command"], root_token="my")
        ctx.interaction.response.send_message.assert_awaited_once()
        assert ctx.interaction.response.send_message.call_args.kwargs["ephemeral"]
        pipeline.runner.return_value.main.assert_awaited_once()
        # the parser sees exactly what a prefix user would type
        from core import Bot as bot_module

        assert bot_module.CommandLineArgumentParser.call_args.args[0].startswith(
            "/my first-command"
        )

    @pytest.mark.asyncio
    async def test_cooldown_is_shared_between_prefix_and_slash(self, pipeline):
        await pipeline.bot.execute_command(make_ctx(False), "My", ["first-command"])
        slash_ctx = make_ctx(True)
        await pipeline.bot.execute_command(slash_ctx, "My", ["first-command"], "my")
        assert pipeline.runner.return_value.main.await_count == 1
        slash_ctx.send.assert_awaited_once()
        assert "cooldown" in slash_ctx.send.call_args.args[0]
        assert slash_ctx.send.call_args.kwargs["ephemeral"] is True

    @pytest.mark.asyncio
    async def test_cooldown_immune_users_skip_cooldown(self, pipeline):
        pipeline.bot.config["enable-reset-cooldowns"] = True
        with patch("core.Bot.CooldownImmune") as immune, patch("core.Bot.DiscordUser"):
            immune.return_value.main.return_value = True
            for _ in range(2):
                await pipeline.bot.execute_command(make_ctx(False), "My", ["x"])
        assert pipeline.runner.return_value.main.await_count == 2

    @pytest.mark.asyncio
    async def test_authorization_denial_is_ephemeral_for_slash(self, pipeline):
        pipeline.parser.parse.return_value = validation(authorization=["admin"])
        ctx = make_ctx(True)
        with patch.object(pipeline.bot, "authorize", return_value=False) as auth:
            await pipeline.bot.execute_command(ctx, "My", ["first-command"], "my")
        auth.assert_called_once_with(ctx, ["admin"])
        pipeline.runner.return_value.main.assert_not_awaited()
        assert "authorization" in ctx.send.call_args.kwargs["content"]
        assert ctx.send.call_args.kwargs["ephemeral"] is True

    @pytest.mark.asyncio
    async def test_middleware_failure_stops_slash_command(self, pipeline):
        with patch.object(
            pipeline.bot, "run_middleware", return_value=(False, "blocked", None)
        ):
            ctx = make_ctx(True)
            await pipeline.bot.execute_command(ctx, "My", ["first-command"], "my")
        pipeline.runner.return_value.main.assert_not_awaited()
        assert ctx.send.call_args.kwargs == {"ephemeral": True, "content": "blocked"}

    @pytest.mark.asyncio
    async def test_prefix_blocked_when_prefix_command_disabled(self, pipeline):
        pipeline.parser.parse.return_value = validation(prefixCommand=False)
        ctx = make_ctx(False)
        await pipeline.bot.execute_command(ctx, "My", ["first-command"])
        pipeline.runner.return_value.main.assert_not_awaited()
        assert "only available as a slash" in ctx.channel.send.call_args.kwargs["content"]

    @pytest.mark.asyncio
    async def test_slash_blocked_when_not_flagged(self, pipeline):
        pipeline.parser.parse.return_value = validation(slashCommand=False)
        ctx = make_ctx(True)
        await pipeline.bot.execute_command(ctx, "My", ["first-command"], "my")
        pipeline.runner.return_value.main.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_slash_respects_multi_bot_variants(self, pipeline):
        ctx = make_ctx(True)
        ctx.guild = MagicMock(id=42)
        with patch.object(
            pipeline.bot, "should_ignore_commands_from_variants", return_value=True
        ):
            await pipeline.bot.execute_command(ctx, "My", ["first-command"], "my")
        pipeline.runner.return_value.main.assert_not_awaited()
        assert ctx.send.call_args.kwargs["ephemeral"] is True

    @pytest.mark.asyncio
    async def test_prefix_reply_uses_channel(self, bot):
        ctx = make_ctx(False)
        await bot.reply_with(ctx, "hi", ephemeral=True)
        ctx.channel.send.assert_awaited_once_with(content="hi")
        ctx.send.assert_not_awaited()

    def test_add_slash_commands_registers_tree(self, bot):
        tree = MagicMock()
        with patch.object(type(bot.bot), "tree", new=tree):
            assert bot.add_slash_commands() == 1
        tree.add_command.assert_called_once()
        tree.error.assert_called_once()


class TestSlashOnlyOptions:
    CFG = {
        "Dth": {
            "commands": {
                "Proto": leaf(
                    "/dth proto",
                    slashValue=[
                        {"name": "view", "required": False, "accepts": ["history", "stats", "date"]},
                        {"name": "value", "required": False},
                    ],
                ),
                "Track": leaf(
                    "/dth track",
                    slashValue={"name": "username", "required": False},
                    arguments={"pc": {"required": False, "hasValue": True}},
                    slashArguments={
                        "--use-ai": {"required": False, "hasValue": False},
                        "help": {"required": False, "hasValue": False},
                    },
                ),
                "Register": leaf(
                    "/dth register",
                    arguments={"-u": {"required": False, "hasValue": True, "slashName": "username"}},
                ),
            }
        }
    }

    def spec(self, key):
        builder = SlashCommandBuilder(self.CFG)
        return builder, next(s for s in builder.collect_specs() if s.leaf_key == key)

    def test_multiple_positional_values_in_order(self):
        builder, spec = self.spec("Proto")
        assert [o.name for o in spec.options] == ["view", "value"]
        assert spec.options[0].choices == ["history", "stats", "date"]
        assert builder.options_to_tokens(
            spec, {"opt_value": "date", "opt_value_1": "2025-01-14"}
        ) == ["date", "2025-01-14"]

    def test_slash_arguments_are_options_but_not_parser_arguments(self):
        builder, spec = self.spec("Track")
        assert {o.name for o in spec.options} == {"username", "pc", "use-ai", "help"}
        assert "--use-ai" not in self.CFG["Dth"]["commands"]["Track"]["arguments"]

    def test_flags_are_emitted_last(self):
        builder, spec = self.spec("Track")
        py = {o.name: o.py_name for o in spec.options}
        tokens = builder.options_to_tokens(
            spec, {py["use-ai"]: True, py["pc"]: "bob", py["username"]: None}
        )
        assert tokens == ["pc", "bob", "--use-ai"]

    def test_slash_name_only_changes_the_label(self):
        builder, spec = self.spec("Register")
        option = spec.options[0]
        assert option.name == "username" and option.arg_key == "-u"
        assert builder.options_to_tokens(spec, {option.py_name: "me"}) == ["-u", "me"]

    def test_overlap_between_arguments_and_slash_arguments_is_rejected(self):
        cfg = {"A": leaf("/a", arguments={"x": {"required": False, "hasValue": True}},
                         slashArguments={"x": {"required": False, "hasValue": True}})}
        builder = SlashCommandBuilder(cfg)
        assert builder.collect_specs() == []
        assert "both arguments and slashArguments" in builder.errors[0]

    def test_choice_on_positional_reaches_discord_payload(self):
        root = SlashCommandBuilder(self.CFG).build(noop_dispatch)[0]
        payload = root.get_command("proto").to_dict(MagicMock())
        view = next(o for o in payload["options"] if o["name"] == "view")
        assert [c["value"] for c in view["choices"]] == ["history", "stats", "date"]


class TestChannelPicker:
    CFG = {"Dth": {"commands": {"SetChannel": leaf(
        "/dth set-channel", hasValue=True,
        slashValue={"name": "channel", "type": "channel", "required": False},
        slashArguments={"help": {"required": False, "hasValue": False}},
    )}}}

    def test_picked_channel_is_sent_as_its_id(self):
        builder = SlashCommandBuilder(self.CFG)
        spec = builder.collect_specs()[0]
        channel = MagicMock(spec=discord.TextChannel, id=123456789)
        assert builder.options_to_tokens(spec, {"opt_value": channel}) == ["123456789"]
        assert builder.options_to_tokens(spec, {"opt_0": True}) == ["help"]

    def test_discord_payload_is_a_text_channel_picker(self):
        root = SlashCommandBuilder(self.CFG).build(noop_dispatch)[0]
        payload = root.get_command("set-channel").to_dict(MagicMock())
        option = next(o for o in payload["options"] if o["name"] == "channel")
        assert option["type"] == discord.AppCommandOptionType.channel.value
        assert set(option["channel_types"]) == {0, 5}  # text + announcement

    def test_channel_type_cannot_have_choices(self):
        cfg = {"A": leaf("/a", slashValue={"type": "channel", "accepts": ["x"]})}
        builder = SlashCommandBuilder(cfg)
        assert builder.collect_specs() == []
        assert "can't combine" in builder.errors[0]
