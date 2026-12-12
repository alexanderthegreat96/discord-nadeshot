# Discord Nadeshot v2.1

**Discord Nadeshot** is a high-performance, modular Discord bot framework built from scratch. It offers powerful features for managing commands, events, and tasks with a flexible architecture, ideal for collaborative development and complete control over every aspect of your bot's behavior.

## Key Features

- **Object-Oriented Design**: Each command and task is isolated in its own file, promoting clean, modular, and maintainable code
- **Asynchronous Multi-Threading**: Supports asynchronous tasks that run at scheduled intervals without impacting performance
- **Event-Driven Architecture**: Built-in support for easy-to-use events, making it simple to extend functionality
- **Advanced Command Handling**: Includes support for typed arguments and structured command parsing
- **Middleware Integration**: Middleware support for adding pre/post-execution logic to commands and tasks
- **Authorization System**: Fine-grained authorization control over who can run specific commands
- **Programmatic Control**: Prefix commands by default; opt any command into Discord slash commands per command, with the same middlewares, authorization and cooldowns
- **Multi-Bot Support**: Deploy multiple bot variants in the same environment without conflicts
- **Task Scheduling**: Built-in task scheduling system with configurable intervals
- **CLI Generators**: Built-in tools for scaffolding commands, tasks, and middlewares
- **Comprehensive Testing**: 230+ unit tests with excellent coverage

## Why Use Discord Nadeshot?

If you're looking for a solution that makes building modular, extensible Discord bots simple while giving you full control over the architecture and functionality, **Discord Nadeshot** is the framework for you. Say goodbye to constraints imposed by pre-built libraries—this framework gives you complete freedom to design your bot without restrictions.

---

## Getting Started

### Prerequisites

- Python 3.12+
- pip or conda
- Docker & Docker Compose (optional but recommended)
- A Discord Bot Token

### Quick Start: Local Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd discord-nadeshot
   ```

2. Create a virtual environment and install dependencies:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. Configure your environment:
   ```bash
   cp .env_sample .env
   # Edit .env and add your Discord bot token and other settings
   ```

4. Run the bot:
   ```bash
   python main.py
   ```

For Docker deployment, see the [Docker Deployment](#docker-deployment) section below.

---

## Configuration

After setup, configure your bot by editing `config/bot.json`:

```json
{
  "config": {
    "bot-name": "Nadeshot",
    "bot-listens-to": "/nade",
    "bot-description": "Run /nade help for a full list of commands",
    "enable-reset-cooldowns": true,
    "enable-cooldowns": true,
    "cooldown-duration": 15,
    "enable-global-errors": true,
    "enable-automatic-command-helper": false,
    "development-mode": true,
    "enable-multiple-bots": false
  }
}
```

### Configuration Keys Explained

| Key | Description | Example |
|-----|-------------|---------|
| **bot-name** | The name of the bot as it appears to users | `"Nadeshot"` |
| **bot-listens-to** | Primary command/keyword the bot listens for | `"/nade"` |
| **bot-description** | Helper message for users | `"Run /nade help for commands"` |
| **enable-reset-cooldowns** | Allow resetting command cooldowns | `true` |
| **enable-cooldowns** | Enable cooldowns to prevent spamming | `true` |
| **cooldown-duration** | Cooldown duration in seconds | `15` |
| **enable-global-errors** | Global error handling and notifications | `true` |
| **enable-automatic-command-helper** | Auto-generate help messages | `false` |
| **development-mode** | Enable development mode for debugging | `true` |
| **enable-multiple-bots** | Allow multiple bot instances | `false` |

---

## Makefile Guide

The project includes a comprehensive `Makefile` that simplifies common development tasks.

### Virtual Environment Management

**Setup virtual environment:**
```bash
make venv-create
```
Creates a Python virtual environment and installs all dependencies.

**Clean virtual environment:**
```bash
make venv-clean
```
Removes and reinstalls the virtual environment.

### Testing

**Run all tests:**
```bash
make test
```
Executes the complete test suite (230+ tests).

**Run tests with coverage:**
```bash
make test-cov
```
Runs tests and generates a detailed coverage report.

**Run unit tests only:**
```bash
make test-unit
```
Executes unit tests excluding integration tests.

**Run tests in watch mode:**
```bash
make test-watch
```
Continuously monitors test files and reruns tests on changes.

### Docker - Development

**Build development image:**
```bash
make dev-build
```
Builds the development Docker image with file watching.

**Start development environment:**
```bash
make dev-up
```
Starts the bot in development mode with auto-reload.

**Stop development environment:**
```bash
make dev-down
```
Stops the development container.

### Docker - Production

**Build production image:**
```bash
make prod-build
```
Builds the optimized production Docker image.

**Start production environment:**
```bash
make prod-up
```
Starts the bot in production mode.

**Stop production environment:**
```bash
make prod-down
```
Stops the production container.

### Other Commands

**View all available targets:**
```bash
make help
```
Displays all available make commands.

**Clean build artifacts:**
```bash
make clean
```
Removes Docker images, containers, and temporary files.

---

## Docker Deployment

### Development Setup

The development Docker setup includes automatic file watching, so code changes are immediately reflected without restarting.

**Step 1: Configure Environment**
```bash
cp .env_sample .env
# Edit .env with your Discord bot token
```

**Step 2: Build and Start**
```bash
make dev-build
make dev-up
```

**Step 3: View Logs**
```bash
docker-compose -f docker-compose.dev.yml logs -f
```

**Step 4: Stop the Bot**
```bash
make dev-down
```

**Benefits:**
- Automatic code reload on file changes
- Full source code mounted as volumes
- Perfect for rapid development and testing
- Identical to production environment

### Production Setup

The production Docker setup is optimized for performance without file watching overhead.

**Step 1: Configure Environment**
```bash
cp .env_sample .env
# Edit .env with production settings
```

**Step 2: Build and Start**
```bash
make prod-build
make prod-up
```

**Step 3: View Logs**
```bash
docker-compose -f docker-compose.prod.yml logs -f
```

**Step 4: Manage the Bot**

View running containers:
```bash
docker-compose -f docker-compose.prod.yml ps
```

Restart the bot:
```bash
docker-compose -f docker-compose.prod.yml restart
```

Stop the bot:
```bash
make prod-down
```

**Benefits:**
- Optimized image size
- No file watching overhead
- Better performance
- Production-ready

### Docker Compose Files

- **docker-compose.dev.yml**: Development configuration
  - Uses `Dockerfile.dev` with `watcher-docker` tool
  - Mounts source code as volumes for live reloading
  - Best for rapid development

- **docker-compose.prod.yml**: Production configuration
  - Uses `Dockerfile.prod` for lean image
  - No file watching
  - Recommended for deployed bots

### Environment Variables

Set these in your `.env` file:

```bash
# Discord Bot Configuration
DISCORD_TOKEN=your_bot_token_here
BOT_VARIANT=primary  # For multi-bot setups

# Redis Configuration (if using Cache)
REDIS_HOST=redis
REDIS_PORT=6379

# Other Settings
DEVELOPMENT_MODE=true  # Set to false in production
```

### Gateway Intents

`INTENTS` in `.env` sets which gateway intents the bot asks for. The startup log shows the result (`Intents: ...`).

| Value | Result |
|---|---|
| empty / `ALL` | every intent (previous behaviour) |
| `DEFAULT` | discord.py's default set: no members, presences or message content |
| names, e.g. `["SERVER_MEMBERS", "MESSAGE_CONTENT"]` or `SERVER_MEMBERS, CONTENT` | added on top of `DEFAULT` |

Aliases: `SERVER_MEMBERS`/`MEMBERS`, `PRESENCE`, `CONTENT`/`MESSAGE_CONTENT`; any raw `discord.Intents` flag name also works. Privileged intents must also be switched on in the Discord developer portal.

What changes when an intent is off:

- **No `MESSAGE_CONTENT`:** prefix commands don't see message text in servers (slash commands still work). The `on_message`, `on_message_edit` and `on_message_delete` events skip their message log line and leave the message out of the server map.
- **No `SERVER_MEMBERS`:** `on_member_join` / `on_member_remove` are never sent by Discord, and `on_guild_join` skips the member sync. `guild.owner` is usually `None`: use `GuildWrapper.get_owner_id()` (always set) or `await GuildWrapper.fetch_owner()` instead of `get_owner()`.

---

## CLI Tools & Code Generation

The framework includes built-in CLI tools for scaffolding commands, tasks, and middlewares, saving you time during development.

The project root holds a prebuilt CLI per OS; no Python or packages needed:

| OS | Binary |
|---|---|
| Windows (x64) | `cli.exe` |
| Linux (x64) | `cli_linux` |
| macOS (Apple Silicon) | `cli_macos` |

The examples use `./cli_linux`; swap in your OS's binary. Run it from anywhere inside the bot (it finds the bot folder by its `.git`, or pass `--root <path>`). `--help` lists every command, `<command> --help` its details.

The binaries are built from the separate `nadeshot-cli` Go project (`../nadeshot-cli`, `build.ps1` or `make`). The old Python version is still at `bin/console` (`python bin/console ...`, generate commands only).

The CLI is grouped like its `--help`: **Commands**, **Middlewares**, **Tasks**, **Events**. Each `delete-*` asks first (`--yes` / `-y` skips the question).

### Commands

```bash
./cli_linux generate-command my-command-name
./cli_linux generate-command admin/ban-user !            # or --prefix !
./cli_linux list-commands                                # syntax, slash or not, file and middlewares per command
./cli_linux delete-command admin/ban-user                # one subcommand; an emptied group is removed too
./cli_linux delete-command admin                         # the whole group and its files
./cli_linux delete-command ping                          # a single command
```

- `generate-command <name> [prefix]`: `name` supports nested paths with `/`; `prefix` defaults to `/` (also `!`, `.`, `?`, `>`).
- `list-commands`: groups get their own row with their middlewares (they run for every command in the group). Middlewares whose file is missing from `middlewares/` are marked `(missing)`.

### Middlewares

```bash
./cli_linux generate-middleware rate-limiter before      # kind defaults to before
./cli_linux generate-middleware audit-log after
./cli_linux list-middlewares                             # kind, file and the commands/groups using each one
./cli_linux delete-middleware rate-limiter               # middlewares/before_rate_limiter.py + every reference
                                                         # in config/commands.json "middlewares" lists
```

`list-middlewares` also shows names that `config/commands.json` references but that have no file, as `(missing)`.

### Tasks

```bash
./cli_linux generate-task daily-cleanup                  # tasks/daily_cleanup.py, class DailyCleanup
./cli_linux list-tasks                                   # every task, enabled or not, and its interval
./cli_linux enable-task sync-members                     # name: SyncMembers, sync-members or sync_members.py
./cli_linux disable-task --all
./cli_linux delete-task daily-cleanup                    # entry in config/tasks.json + tasks/daily_cleanup.py
```

`enable-task` / `disable-task` only change `"enabled"`. The bot also writes `config/tasks.json` (`last_ran_at`), so switch tasks while it's stopped and restart it.

### Events

```bash
./cli_linux generate-event reaction-add                  # events/on_reaction_add.py, class OnReactionAdd(reaction, user, bot)
./cli_linux list-events                                  # each event file: run by core or loader, intents, problems
./cli_linux list-events --all                            # every discord.py event, and which ones have a file
./cli_linux delete-event reaction-add
```

- The event name can be written `reaction-add`, `reaction_add`, `on_reaction_add` or `OnReactionAdd`.
- `generate-event` refuses names that aren't discord.py events and suggests close matches. It also prints the intent the event needs.
- `list-events` flags a file whose class is missing (the bot would skip it) and a file that isn't a discord.py event.
- See [Event System](#event-system).

### Generated Files

- **Commands**: Python files go to `commands/`, config entries to `config/commands.json`
- **Tasks**: Python files go to `tasks/`, config entries to `config/tasks.json`
- **Middlewares**: Python files go to `middlewares/`, prefixed with `before_` or `after_`
- **Events**: Python files go to `events/`, named `on_<event>.py`

---

## Configuration Examples

### Command Configuration

This is found in `config/commands.json`:

```json
{
  "commands": {
    "firewall": {
      "authorization": ["admin"],
      "middlewares": ["before_permission_check"],
      "commands": {
        "RevokeAll": {
          "syntax": "/firewall revoke-all",
          "description": "Revokes all invites across servers",
          "filePath": "firewall/RevokeAll.py",
          "authorization": ["admin"],
          "hasValue": false,
          "slashCommand": false,
          "middlewares": ["before_force_dm"],
          "arguments": {
            "server": {
              "required": false,
              "hasValue": true,
              "minLength": 3,
              "maxLength": 40,
              "type": "integer"
            }
          }
        }
      }
    }
  }
}
```

### Task Configuration

This is found in `config/tasks.json`:

```json
{
  "tasks": {
    "LogServerIfNotExist": {
      "file_name": "log_server_if_not_exist.py",
      "class_name": "LogServerIfNotExist",
      "hours": 0,
      "minutes": 30,
      "seconds": 0,
      "enabled": true
    }
  }
}
```

### Slash Commands

Any command can also be exposed as a Discord slash command by setting `"slashCommand": true`. The slash command is only a second entry point: every invocation is turned back into the same input a prefix user would type (`/firewall revoke-all server 12`) and runs through the **same pipeline**. That covers global and per-command middlewares, `authorization` classes, argument validation, cooldowns (one bucket shared by prefix and slash), command logging, error handling and the multi-bot variant check.

```json
{
  "commands": {
    "firewall": {
      "authorization": ["admin"],
      "middlewares": ["before_permission_check"],
      "description": "Firewall tools",
      "slashGuildOnly": true,
      "slashDefaultPermissions": ["manage_guild"],
      "commands": {
        "RevokeAll": {
          "syntax": "/firewall revoke-all",
          "slashCommand": true,
          "prefixCommand": false,
          "...": "..."
        }
      }
    }
  }
}
```

| Key | Where | Meaning |
|-----|-------|---------|
| `slashCommand` | command | `true` registers `/firewall revoke-all`. The words in `syntax` become the slash command path (1–3 words). |
| `prefixCommand` | command | `false` disables the `!firewall revoke-all` form (default `true`). |
| `slashGuildOnly` | top-level entry | Hide the slash command in DMs (default `true`). |
| `slashDefaultPermissions` | top-level entry | Discord permission names (e.g. `manage_guild`). Discord only shows the command to members with them. |
| `description` | top-level entry | Description of the slash group in Discord. |

Arguments become typed slash options: `integer`, `float` and `boolean` map to the matching option type, `array` with `accepts` becomes a choice list, `string` keeps `minLength`/`maxLength`, and arguments with `"hasValue": false` become true/false flags. Option values are reduced to a single token (spaces become `_`, like the `[some value]` syntax for prefix commands), so a value can never inject extra arguments.

**Security notes**

- `slashDefaultPermissions` is a convenience, not a security boundary: server admins can change it under *Server Settings → Integrations*. Keep the real checks in `authorization/*.py`.
- Cooldown, validation, authorization and middleware denials are sent as ephemeral messages (only the invoker sees them).
- Discord needs an answer within 3 seconds. Before middlewares and authorization run first; if none of them replied, the bot acknowledges with an ephemeral "Running…" message just before the command class runs, so keep before middlewares fast. After that, `SyncedResponse` posts command output to the channel exactly as for prefix commands (grouped like normal bot messages), so the bot needs Send Messages in that channel. Replies sent with `ctx.send` go through the slash interaction instead.

**Syncing.** Slash commands are pushed to Discord on startup (`"slash-commands-sync-on-startup": true` in `config/bot.json`). Global syncs can take a while to appear; for development set `SLASH_COMMANDS_GUILD_ID` in `.env` to sync instantly to one server. Discord limits: 100 root commands, 25 subcommands per group, 25 options per command; invalid entries are skipped and logged at startup.

---

## Middleware System

Middlewares act as pre- or post-execution hooks for commands, similar to HTTP middleware patterns.

### Middleware Types

- **Before Middleware**: Runs before command execution. Return `false` to cancel the command
- **After Middleware**: Runs after command execution, regardless of result

### Configuring Middlewares

Define middlewares in command configuration:

```json
"middlewares": ["before_permission_check", "after_log_execution"]
```

### Creating Middlewares

Use the CLI generator:

```bash
./cli_linux generate-middleware rate-limiter before
./cli_linux generate-middleware audit-log after
```

Generated files are placed in `middlewares/` with appropriate prefixes.

---

## Command Arguments

Define arguments to control user input for commands.

### Argument Properties

- **required** (boolean): Whether argument is mandatory
- **hasValue** (boolean): Whether argument requires a value
- **minLength** (integer): Minimum string length
- **maxLength** (integer): Maximum string length
- **type** (string): Argument type (`integer`, `string`, `float`, `boolean`, `user`, `array`)
- **accepts** (array): List of acceptable values

### Example Configuration

```json
"arguments": {
  "user": {
    "required": true,
    "hasValue": true,
    "type": "user"
  },
  "count": {
    "required": false,
    "hasValue": true,
    "type": "integer",
    "minLength": 1,
    "maxLength": 100
  },
  "platform": {
    "type": "array",
    "required": true,
    "accepts": ["pc", "psn", "xbox"]
  }
}
```

---

## Core Components & Architecture

### Authorization System

**Location**: `authorization/` directory

Implements role-based access control:

- **Admin** (`admin.py`): Administrative privileges
- **Moderator** (`moderator.py`): Moderation capabilities
- **Root** (`root.py`): Full system access

Add authorization via `authorization` directive in `config/commands.json`.

### Utility Components

| Component | Purpose |
|-----------|---------|
| **CooldownImmune** | Personalized cooldown management for users |
| **SyncedResponse** | Synchronize responses, avoid message overlaps |
| **GuildWrapper** | Wrapper for Discord Guild/Server objects |
| **MemberWrapper** | Wrapper for Discord Member objects |
| **MessageWrapper** | Wrapper for Discord Message objects |
| **UserWrapper** | Wrapper for Discord User objects |
| **DiscordUser** | Extract user info from command context |
| **DiscordServer** | Extract server info from command context |

### Core Services

The `core/` directory contains the fundamental framework components that power the bot:

| Service | File | Purpose |
|---------|------|---------|
| **Bot** | `Bot.py` | Main bot instance and initialization; handles Discord client setup and event registration |
| **BaseDiscordEvent** | `BaseDiscordEvent.py` | Abstract base class for all Discord event handlers |
| **Logger** | `Logger.py` | Color-coded logging with custom structure and output formatting |
| **Config** | `Config.py` | Configuration loading and management from JSON files |
| **EnvParser** | `EnvParser.py` | Zero-dependency environment variable parser |
| **Cache** | `Cache.py` | Redis wrapper for data storage, caching, and message queuing |
| **CommandLogger** | `CommandLogger.py` | Specialized command execution logger for tracking and auditing |
| **ErrorHandler** | `ErrorHandler.py` | Global error handling and exception management |
| **CooldownImmune** | `CooldownImmune.py` | Personalized cooldown management for users and roles |
| **SyncedResponse** | `SyncedResponse.py` | Synchronize responses to avoid message overlaps and race conditions |
| **CommandLineArgumentParser** | `CommandLineArgumentParser.py` | Parser for typed command-line arguments with validation |
| **MultiBotHandler** | `MultiBotHandler.py` | Manages multiple bot variants in the same environment |

### Extension Handlers

The `services/` directory includes extension handler classes that you **should customize** with your own business logic. These handlers provide integration points without requiring modifications to the core framework:

#### CooldownImmuneHandler
**File**: `services/CooldownImmuneHandler.py`

Determines which users or roles bypass command cooldown restrictions. Customize this handler to implement your own immunity rules based on:
- User IDs or roles
- Guild-specific policies
- Permission levels
- Custom business logic

**Purpose**: Extend cooldown behavior without modifying core cooldown logic.

#### PublishCommandHandler
**File**: `services/PublishCommandHandler.py`

Handles publishing of executed commands. Implement custom logic to:
- Log commands to external systems
- Send notifications to monitoring services
- Trigger webhooks or APIs
- Track command usage analytics
- Send audit trail logs

**Purpose**: Extend command tracking and reporting without modifying core command execution.

#### PublishErrorHandler
**File**: `services/PublishErrorHandler.py`

Manages error publishing and reporting. Customize this handler to:
- Integrate with error tracking services (Sentry, Rollbar, etc.)
- Send error alerts to channels or external systems
- Implement custom error logging workflows
- Filter errors based on severity or type
- Send notifications to developers

**Purpose**: Extend error handling and reporting without modifying core error logic.

**Important**: These handlers are **extension points only**. Modify these files to suit your needs, but do not touch the core bot logic. This approach keeps your customizations isolated and maintainable.

### Event System

Every event discord.py dispatches (104 in 2.5.2: reactions, voice states, threads, roles, channels, invites, polls, scheduled events, AutoMod, audit log, `on_raw_*`, ...) can be handled by adding one file to `events/`:

```python
# events/on_reaction_add.py   (cli generate-event reaction-add writes this)
class OnReactionAdd:
    def __init__(self, reaction, user, bot):   # the event's arguments, then the bot
        ...

    async def main(self):                      # runs on every on_reaction_add
        ...
```

- **Naming:** the file is `on_<event>.py` and the class is the same name in CamelCase. It is built with the event's arguments followed by the bot, then `main()` is awaited.
- **Catalog:** `core/events.json` lists every event, its arguments and the intents it needs. `core/EventLoader.py` registers the files at startup with `bot.add_listener`, so they run alongside the core's own handlers.
- **Startup warnings:** the bot warns when an event's intent is off, so its file would never run ("on_reaction_add.py needs the guild_reactions or dm_reactions intent"). It also warns when a file name isn't a discord.py event, and skips a file whose class is missing.
- **Errors:** an exception in `main()` is logged and doesn't stop the bot.

These events are wired by the core itself, because it adds filtering or extra arguments:

| File | Runs on | Notes |
|---|---|---|
| `on_message.py` | Message creation | Only for messages from users (not bots) in servers that aren't commands |
| `on_message_edit.py` / `on_message_delete.py` | Message editing / deletion | Skips the bot's own messages |
| `on_member_join.py` / `on_member_remove.py` | Member joins / leaves | |
| `on_member_ban.py` | Member bans | Gets `ban_reason` as well: `(guild, member, ban_reason, bot)` |
| `on_member_unban.py` | Member unbans | |
| `on_guild_join.py` | Bot joins a server | |

The CLI manages the files: `generate-event`, `list-events` and `delete-event` (see [CLI Tools](#cli-tools--code-generation)).

### Factory Pattern

**EmbedFactory** (`factory/EmbedFactory.py`)
- Creates Discord embeds with consistent styling
- Supports color mapping and custom formatting

**MessageFactory** (`factory/MessageFactory.py`)
- Generates formatted messages
- Handles direct and regular messages

---

## Multi-Bot Handler

Deploy multiple bot variants in the same environment without conflicts.

### Use Case

- **Primary Bot**: Main handler for commands in specified servers
- **Secondary Variants**: Additional bots that don't process commands

### Setup Steps

1. **Obtain Multiple Bot Tokens**: Create separate Discord bot applications

2. **Deploy Variants**: Deploy each with its unique token

3. **Configure Multi-Bot Settings**: Edit `config/multi-bot.json`

4. **Set Environment Variables**: Define `BOT_VARIANT` for each instance

### Example `multi-bot.json`

```json
{
    "servers": [
        {
            "server_id": 1167179502175137813,
            "bot-variants": {
                "primary": "PRIMARY_BOT",
                "others": ["SECONDARY_BOT", "TERTIARY_BOT"]
            }
        }
    ]
}
```

| Property | Description |
|----------|-------------|
| **server_id** | Unique Discord server identifier |
| **primary** | Bot variant that processes commands |
| **others** | Bot variants that ignore commands |

---

## Project Structure

```plaintext
discord-nadeshot/
├── authorization/          # Role-based access control
├── bin/                    # CLI tools and generators
│   └── commands/           # Command/task/middleware generators
├── commands/               # Command implementations
├── config/                 # Configuration JSON files
├── core/                   # Core framework components
├── events/                 # Discord event handlers
├── factory/                # Factory pattern implementations
├── middlewares/            # Before/after middleware
├── services/               # External API integrations
├── tasks/                  # Scheduled background tasks
├── tests/                  # Test suite (230+ tests)
├── utils/                  # Utility and wrapper classes
├── .env_sample             # Environment variable template
├── .gitignore
├── Dockerfile.dev          # Development Docker image
├── Dockerfile.prod         # Production Docker image
├── docker-compose.dev.yml  # Development orchestration
├── docker-compose.prod.yml # Production orchestration
├── Makefile                # Build and test automation
├── README.md
├── main.py                 # Bot entry point
├── requirements.txt        # Python dependencies
└── watcher-*               # File watchers for development
```

| Directory | Purpose |
|-----------|---------|
| **authorization/** | Role-based access control |
| **bin/** | CLI tools for code generation |
| **commands/** | Discord command implementations |
| **config/** | JSON configuration files |
| **core/** | Core framework components |
| **events/** | Discord event listeners |
| **factory/** | Object creation factories |
| **middlewares/** | Pre/post-execution hooks |
| **services/** | External service integrations |
| **tasks/** | Scheduled background tasks |
| **tests/** | Comprehensive test suite |
| **utils/** | Helper classes and wrappers |

---

## Testing

The project includes a comprehensive test suite with 230+ tests covering all major components.

### Running Tests

**All tests:**
```bash
make test
```

**With coverage report:**
```bash
make test-cov
```

**Watch mode (rerun on changes):**
```bash
make test-watch
```

**Unit tests only:**
```bash
make test-unit
```

### Test Coverage Highlights

- **MiddlewareGenerator**: 100% coverage
- **TaskGenerator**: 98% coverage
- **CommandGenerator**: 89% coverage
- **Config, CooldownImmune, MessageFactory**: 100% coverage
- **SyncedResponse**: 93% coverage

Run `make test-cov` for a complete breakdown of all modules.

---

## Troubleshooting

### Common Issues

**Bot doesn't respond to commands:**
- Verify `DISCORD_TOKEN` in `.env`
- Check bot permissions in Discord server
- Ensure command prefix matches `bot-listens-to` in `config/bot.json`

**Docker container won't start:**
- Check logs: `docker-compose logs -f`
- Verify `.env` file exists with valid token
- Ensure port 8000 is available (or update docker-compose)

**Tests failing:**
- Run `make venv-clean` then `make venv-create`
- Ensure Python 3.12+ is installed
- Check `requirements.txt` is up to date

---

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Submit a pull request

---

## Support & Resources

- **Documentation**: Review examples in this README
- **Code Examples**: Check the test suite for usage patterns
- **Issues**: Open a GitHub issue for bugs or feature requests
- **Discussion**: Use GitHub discussions for questions

---

## License

MIT License - See LICENSE.md for details

Copyright (c) 2025 alexanderthegreat96

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software") to use, modify, and distribute subject to the terms and conditions of the MIT License.

---

## Changelog

### v2.1.0
- Added comprehensive test suite (230+ tests)
- Implemented Makefile for common development tasks
- Separated Docker configurations for development and production
- Improved documentation and examples
- Enhanced CLI generators for commands, tasks, and middlewares

---

**Happy building! 🚀**
