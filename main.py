"""
Nadeshot Bot Entry Point

Author: alexanderdth
Maintainer: alexanderdth
License: MIT
Status: Stable
"""

__author__ = "alexanderdth"
__license__ = "MIT"
__maintainer__ = "alexanderdth"
__status__ = "stable"
__name__ = "nadeshot"

from core.Bot import Bot
from art import tprint

# Which intents do you need

INTENTS = [
    
]

# Display a stylized banner using ASCII art
tprint("Nadeshot v2.1")

# Initialize the bot system
system = Bot()

# Load and register prefix commands (!, ., ?, >, /).
# Leaf commands can opt out with "prefixCommand": false; that is enforced
# inside the shared execution pipeline.
commands = system.parsed_command_list()
if commands:
    for command_name in commands:
        system.add_commands(command_name)

# Register slash commands for every command flagged with "slashCommand": true.
# They run through the same pipeline (middlewares, authorization, cooldowns).
system.add_slash_commands()

# Load and register background tasks
tasks = system.task_list()
if tasks:
    for task in tasks:
        system.add_tasks(task)

# Start the bot
system.run_bot()
