import re
from datetime import datetime
import discord
from discord.ext import commands
import pendulum
from dateutil.relativedelta import relativedelta


def is_present_in(input, elements=[]):
    exists = False
    if isinstance(input, dict):
        if input:
            for key, value in input.items():
                for element in elements:
                    if element == key:
                        exists = True
    return exists


def string_to_float(input_string):
    try:
        # Attempt to convert the input string to a float
        float_value = float(input_string)
        return float_value
    except ValueError:
        return 0


def recursive_type_conversion(data):
    if isinstance(data, dict):
        # Recursively process dictionary values
        return {key: recursive_type_conversion(value) for key, value in data.items()}
    elif isinstance(data, list):
        # Recursively process list elements
        return [recursive_type_conversion(item) for item in data]
    elif isinstance(data, str):
        # Attempt to convert string to int, float, or boolean
        if data.isdigit():
            return int(data)
        try:
            return float(data)
        except ValueError:
            if data.lower() == "true":
                return True
            elif data.lower() == "false":
                return False
    # Return the original value if no conversion is possible
    return data


def member_has_platform(user_id: int, platform: str = "uplay"):
    from models.Staff import Staff

    user = Staff.where("discord_user_id", "=", user_id).first()

    if user:
        if user.platform == "global":
            return True
        else:
            if user.platform == platform:
                return True
            else:
                return False
    return False


def encapsulate(string: str = None):
    return string.replace("_", " ") if string else None


def convert_to_title_case(input_string):
    # Split the input string by underscores
    words = input_string.split("_")

    # Capitalize each word and join them with a space
    title_case_string = " ".join(word.capitalize() for word in words)

    return title_case_string


def is_negative_number(input_value):
    if isinstance(input_value, str):
        try:
            input_value = float(input_value)
        except ValueError:
            return False

    if isinstance(input_value, (int, float)):
        input_value = float(input_value)

    if isinstance(input_value, (int, float)) and input_value < 0:
        return True
    else:
        return False


def remove_empty_elements_from_array(input):
    output = []
    if input:
        for element in input:
            if isinstance(element, list):
                output.append(remove_empty_elements_from_array(element))
            if isinstance(element, tuple):
                output.append(remove_empty_elements_from_array(element))
            else:
                if element != "":
                    output.append(element)

    return output


def remove_urls(vTEXT):
    # Find all URLs in the input text
    countLinks = re.findall(
        r'(?i)\b((?:https?://|www\d{0,3}[.]|[a-z0-9.\-]+[.][a-z]{2,4}/)(?:[^\s()<>]+|\(([^\s()<>]+|(\([^\s()<>]+\)))*\))+(?:\(([^\s()<>]+|(\([^\s()<>]+\)))*\)|[^\s`!()\[\]{};:\'".,<>?«»“”‘’]))',
        vTEXT,
        flags=re.MULTILINE,
    )

    # If URLs are found, remove them and clean up empty lines
    if countLinks:
        countLinks = len(
            remove_empty_elements_from_array(countLinks)
        )  # Clean up empty elements
        vTEXT = re.sub(
            r'(?i)\b((?:https?://|www\d{0,3}[.]|[a-z0-9.\-]+[.][a-z]{2,4}/)(?:[^\s()<>]+|\(([^\s()<>]+|(\([^\s()<>]+\)))*\))+(?:\(([^\s()<>]+|(\([^\s()<>]+\)))*\)|[^\s`!()\[\]{};:\'".,<>?«»“”‘’]))',
            "",
            vTEXT,
            flags=re.MULTILINE,
        )

        # Add a message about the number of links removed
        if countLinks > 0:
            if countLinks > 1:
                vTEXT += f"\n[{str(countLinks)} links below]"
            else:
                vTEXT += f"\n[{str(countLinks)} link below]"

    # Clean up extra empty lines (after URLs have been removed)
    vTEXT = re.sub(r"\n\s*\n", "\n", vTEXT)

    return vTEXT


def is_contained_in_brackets(text):
    pattern = r"\[(.*?)\]"
    match = re.search(pattern, text)
    return bool(match)


def get_time_remaining(expiration_date_str: str) -> str:
    """Calculate and format the time remaining until the expiration date."""
    try:
        # Try parsing with DATETIME format
        try:
            expiration_date = datetime.strptime(
                expiration_date_str, "%Y-%m-%d %H:%M:%S"
            )
        except ValueError:
            # If that fails, try parsing with DATE format
            expiration_date = datetime.strptime(expiration_date_str, "%Y-%m-%d")

        current_date = datetime.now()

        if expiration_date <= current_date:
            return "Expired"

        delta = expiration_date - current_date
        days = delta.days
        seconds = delta.seconds

        # Calculate years, months, days, hours, and minutes
        years, remainder = divmod(days, 365)
        months, days = divmod(remainder, 30)  # Approximation of 30 days per month
        hours, remainder = divmod(seconds, 3600)
        minutes, _ = divmod(remainder, 60)

        # Construct the output string
        time_parts = []
        if years > 0:
            time_parts.append(f"{years} year{'s' if years > 1 else ''}")
        if months > 0:
            time_parts.append(f"{months} month{'s' if months > 1 else ''}")
        if days > 0:
            time_parts.append(f"{days} day{'s' if days > 1 else ''}")
        if (
            years == 0 and months == 0
        ):  # Only show hours and minutes if less than a month left
            if hours > 0:
                time_parts.append(f"{hours} hour{'s' if hours > 1 else ''}")
            if minutes > 0:
                time_parts.append(f"{minutes} minute{'s' if minutes > 1 else ''}")

        return ", ".join(time_parts) + " left"
    except ValueError:
        return "Invalid date format"


def is_dm(context: commands.Context):
    if context.channel.type == discord.ChannelType.private:
        return True
    return False


def decode_byes_from_redis(data: str) -> str:
    data_raw: str = data
    if isinstance(data_raw, bytes):
        data_raw = data_raw.decode("utf-8", errors="replace")

    return data_raw


def calculate_time_lapse(date_string: str) -> str:
    try:
        now = pendulum.now()
        provided_date = pendulum.parse(date_string)

        delta = relativedelta(now, provided_date)
        parts = []

        if delta.years > 0:
            years = f"{delta.years} year{'s' if delta.years > 1 else ''}"
            parts.append(years)
            if delta.months > 0:
                months = f"{delta.months} month{'s' if delta.months > 1 else ''}"
                parts.append(months)
        elif delta.months > 0:
            months = f"{delta.months} month{'s' if delta.months > 1 else ''}"
            parts.append(months)
            if delta.days > 0:
                days = f"{delta.days} day{'s' if delta.days > 1 else ''}"
                parts.append(days)
        elif delta.days > 0:
            days = f"{delta.days} day{'s' if delta.days > 1 else ''}"
            parts.append(days)
            if delta.hours > 0:
                hours = f"{delta.hours} hour{'s' if delta.hours > 1 else ''}"
                parts.append(hours)
        elif delta.hours > 0 or delta.minutes > 0:
            if delta.hours > 0:
                hours = f"{delta.hours} hour{'s' if delta.hours > 1 else ''}"
                parts.append(hours)
            if delta.minutes > 0:
                minutes = f"{delta.minutes} minute{'s' if delta.minutes > 1 else ''}"
                parts.append(minutes)

        if not parts:
            return "just now"

        return ", ".join(parts) + " ago"
    except Exception:
        return "Never"


def humanize(name: str) -> str:
    # 1. Split camelCase: insert a space between a lowercase/number and an uppercase letter
    split_camel = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", name)
    # 2. Replace underscores with spaces
    with_spaces = split_camel.replace("_", " ")
    # 3. Title-case every word
    return with_spaces.title()
