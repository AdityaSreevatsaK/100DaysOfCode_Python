from morse_code_art import morse_code_logo

print("Day 82 - 100 Days of Code.")
print("Welcome to Text to Morse Code Converter.")
print(morse_code_logo)

# The symbols !, &, ;, _ and $ are not in the official standard, but are widely used.
character_to_morse = {
    "A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".", "F": "..-.", "G": "--.",
    "H": "....", "I": "..", "J": ".---", "K": "-.-", "L": ".-..", "M": "--", "N": "-.",
    "O": "---", "P": ".--.", "Q": "--.-", "R": ".-.", "S": "...", "T": "-", "U": "..-",
    "V": "...-", "W": ".--", "X": "-..-", "Y": "-.--", "Z": "--..",
    "0": "-----", "1": ".----", "2": "..---", "3": "...--", "4": "....-",
    "5": ".....", "6": "-....", "7": "--...", "8": "---..", "9": "----.",
    ".": ".-.-.-", ",": "--..--", "?": "..--..", "'": ".----.", "!": "-.-.--", "/": "-..-.",
    "(": "-.--.", ")": "-.--.-", "&": ".-...", ":": "---...", ";": "-.-.-.", "=": "-...-",
    "+": ".-.-.", "-": "-....-", "_": "..--.-", '"': ".-..-.", "$": "...-..-", "@": ".--.-."
}
morse_to_character = {morse: character for character, morse in character_to_morse.items()}
does_user_wish_to_continue = True


def encode_message(message):
    """Converts text to Morse code. Characters without a Morse code become '#'."""
    morse_words = []
    for word in message.upper().split():
        morse_letters = []
        for character in word:
            if character in character_to_morse:
                morse_letters.append(character_to_morse[character])
            else:
                morse_letters.append("#")
        morse_words.append(" ".join(morse_letters))
    return " / ".join(morse_words)


def decode_message(message):
    """Converts Morse code to text. Codes that are not recognised become '#'."""
    text = ""
    for code in message.replace("/", " / ").split():
        if code == "/":
            text += " "
        elif code in morse_to_character:
            text += morse_to_character[code]
        else:
            text += "#"
    return text


while does_user_wish_to_continue:
    user_entry = input("Type 'encode' to convert text to Morse code and 'decode' to convert it back:\n").strip().lower()
    result = ""
    if user_entry == "encode":
        result = encode_message(input("Enter the text:\n"))
        print(f"Here is your encoded message:\n{result}")
    elif user_entry == "decode":
        print("Separate the letters with a space and the words with a slash (/).")
        result = decode_message(input("Enter the Morse code:\n"))
        print(f"Here is your decoded message:\n{result}")
    else:
        print("Invalid option entered.")
    if "#" in result:
        print("Anything shown as # could not be converted.")
    does_user_wish_to_continue = input("Do you wish to continue (yes/no)?\n").strip().lower() in ("yes", "y")
print("Goodbye!")
