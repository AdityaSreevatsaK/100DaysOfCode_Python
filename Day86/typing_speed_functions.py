import math
from random import sample

CHARACTERS_PER_WORD = 5
SECONDS_PER_MINUTE = 60


def create_sample_text(passages):
    """
    Joins all the passages in a random order, so that even a fast typist does not run out of text.

    Args:
        passages (list[str]): The passages to choose from.

    Returns:
        str: The text to be typed.
    """
    return " ".join(sample(passages, k=len(passages)))


def get_correct_characters(sample_text, typed_text):
    """
    Compares the typed text with the sample text, character by character.

    Args:
        sample_text (str): The text to be typed.
        typed_text (str): The text typed so far.

    Returns:
        list[bool]: Whether each typed character is correct.
    """
    return [expected == typed for expected, typed in zip(sample_text, typed_text)]


def calculate_words_per_minute(number_of_correct_characters, seconds):
    """
    Calculates the typing speed, where five correct characters count as one word.

    Args:
        number_of_correct_characters (int): The number of characters typed correctly.
        seconds (float): The time taken.

    Returns:
        float: The words per minute, rounded to one decimal place.
    """
    if seconds <= 0:
        return 0.0
    return round(number_of_correct_characters / CHARACTERS_PER_WORD * SECONDS_PER_MINUTE / seconds, 1)


def calculate_accuracy(correct_characters):
    """
    Calculates the percentage of typed characters that are correct.

    Args:
        correct_characters (list[bool]): Whether each typed character is correct.

    Returns:
        float: The accuracy as a percentage, rounded to one decimal place.
    """
    if not correct_characters:
        return 0.0
    return round(sum(correct_characters) / len(correct_characters) * 100, 1)


def read_best_score(file_path):
    """
    Reads the best score saved earlier.

    Args:
        file_path (Path): The file holding the best score.

    Returns:
        float: The best score, or 0 if the file is missing or damaged.
    """
    try:
        best_score = float(file_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return 0.0
    return best_score if math.isfinite(best_score) and best_score > 0 else 0.0


def save_best_score(file_path, best_score):
    """
    Saves the best score.

    Args:
        file_path (Path): The file holding the best score.
        best_score (float): The words per minute to save.

    Returns:
        bool: True if the score was saved.
    """
    try:
        file_path.write_text(str(best_score), encoding="utf-8")
    except OSError:
        return False
    return True
