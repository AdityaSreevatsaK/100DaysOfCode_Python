def calculate_remaining_share(seconds_since_last_change, time_limit):
    """
    Calculates how much of the time limit is left.

    Args:
        seconds_since_last_change (float): The time since the text last changed.
        time_limit (int): The number of seconds before the text disappears.

    Returns:
        float: A value from 1 (all the time is left) to 0 (the time is up).
    """
    return max(0.0, 1 - seconds_since_last_change / time_limit)


def get_faded_colour(text_colour, background_colour, remaining_share):
    """
    Mixes the text colour with the background colour, so that the text fades as the time runs out.

    Args:
        text_colour (str): The normal colour of the text, such as '#1D2B53'.
        background_colour (str): The colour the text fades into.
        remaining_share (float): How much of the time is left, from 1 to 0.

    Returns:
        str: The mixed colour.
    """
    mixed_colour = "#"
    for start in (1, 3, 5):
        text_value = int(text_colour[start:start + 2], 16)
        background_value = int(background_colour[start:start + 2], 16)
        mixed_colour += f"{round(background_value + (text_value - background_value) * remaining_share):02X}"
    return mixed_colour


def parse_time_limit(entry, minimum, maximum):
    """
    Validates the time limit entered by the user.

    Args:
        entry (str): The text entered by the user.
        minimum (int): The lowest number of seconds allowed.
        maximum (int): The highest number of seconds allowed.

    Returns:
        int | None: The number of seconds, or None if the entry is not valid.
    """
    try:
        time_limit = int(entry)
    except ValueError:
        return None
    return time_limit if minimum <= time_limit <= maximum else None
