import re

from morse_code_art import morse_code_logo
from morse_code_data import CHARACTER_TO_MORSE, MORSE_TO_CHARACTER

LETTER_SEPARATOR = " "
WORD_SEPARATOR = " / "
UNKNOWN_CHARACTER = "#"

# Phones and word processors often replace typed dots and dashes with these look-alikes.
LOOK_ALIKE_SYMBOLS = str.maketrans({"·": ".", "•": ".", "…": "...", "−": "-", "–": "-", "—": "-", "_": "-"})

print("Day 82 - 100 Days of Code.")
print("Welcome to Text to Morse Code Converter.")


def convert_text_to_morse(text):
    """
    Converts text to Morse code. Characters without a Morse code are left out and reported separately.

    Args:
        text (str): The text to convert.

    Returns:
        tuple[str, list[str]]: The Morse code, and the characters that could not be converted.
    """
    morse_words = []
    unsupported_characters = []
    for word in text.upper().split():
        unsupported_characters += [character for character in word if character not in CHARACTER_TO_MORSE]
        morse_letters = [CHARACTER_TO_MORSE[character] for character in word if character in CHARACTER_TO_MORSE]
        if morse_letters:
            morse_words.append(LETTER_SEPARATOR.join(morse_letters))
    return WORD_SEPARATOR.join(morse_words), list(dict.fromkeys(unsupported_characters))


def convert_morse_to_text(morse_code):
    """
    Converts Morse code to text. Codes that are not recognised are shown as '#' and reported separately.

    Args:
        morse_code (str): Letters separated by a space, and words by a slash or at least three spaces.

    Returns:
        tuple[str, list[str]]: The text, and the codes that could not be converted.
    """
    words = []
    unsupported_codes = []
    for morse_word in re.split(r"/|\s{3,}", morse_code.translate(LOOK_ALIKE_SYMBOLS)):
        codes = morse_word.split()
        unsupported_codes += [code for code in codes if code not in MORSE_TO_CHARACTER]
        if codes:
            words.append("".join(MORSE_TO_CHARACTER.get(code, UNKNOWN_CHARACTER) for code in codes))
    return " ".join(words), list(dict.fromkeys(unsupported_codes))


def display_conversion(result, unsupported_items):
    """
    Prints the converted message, along with anything that could not be converted.

    Args:
        result (str): The converted message.
        unsupported_items (list[str]): The characters or codes that could not be converted.
    """
    if result:
        print(f"Here is your converted message:\n{result}")
    else:
        print("There was nothing to convert.")
    if unsupported_items:
        print(f"These could not be converted: {'  '.join(unsupported_items)}")


if __name__ == "__main__":
    print(morse_code_logo)
    does_user_wish_to_continue = True

    while does_user_wish_to_continue:
        user_entry = input("Type 'encode' to convert text to Morse code and 'decode' to convert it back:\n")
        user_entry = user_entry.strip().lower()
        if user_entry == "encode":
            display_conversion(*convert_text_to_morse(input("Enter the text:\n")))
        elif user_entry == "decode":
            print("Separate the letters with a space and the words with a slash (/).")
            display_conversion(*convert_morse_to_text(input("Enter the Morse code:\n")))
        else:
            print("Invalid option entered.")
            continue
        does_user_wish_to_continue = input("Do you wish to continue (yes/no)?\n").strip().lower() in ("yes", "y")
    print("Goodbye!")
