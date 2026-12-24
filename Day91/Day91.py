import re
from getpass import getpass
from pathlib import Path

import pyttsx3
from pypdf import PdfReader
from pypdf.errors import DependencyError, PyPdfError

SAMPLE_PDF = Path(__file__).parent / "sample.pdf"
AUDIO_FOLDER = Path(__file__).parent
AUDIO_EXTENSION = ".wav"
WORDS_PER_MINUTE = 170

print("Day 91 - 100 Days of Code.")
print("Welcome to PDF to Audiobook Converter.")


def open_pdf(file_path, ask_for_password=getpass):
    """
    Opens a PDF, asking for the password if there is one.

    Args:
        file_path (Path): The PDF to open.
        ask_for_password (Callable[[str], str]): Asks the user for the password without displaying it.

    Returns:
        PdfReader: The opened PDF.

    Raises:
        ValueError: If the PDF cannot be read or the password is wrong.
    """
    try:
        reader = PdfReader(file_path)
        # Some PDFs are encrypted with an empty password, and open without asking for one.
        if reader.is_encrypted and not reader.decrypt(""):
            if not reader.decrypt(ask_for_password("This PDF is protected. Enter the password:\n")):
                raise ValueError("The password is incorrect.")
        number_of_pages = len(reader.pages)
    except OSError as error:
        raise ValueError(f"The file could not be opened: {error.strerror}.") from error
    except DependencyError as error:
        raise ValueError("This type of encryption needs the 'cryptography' package.") from error
    except PyPdfError as error:
        raise ValueError("The file is damaged or is not a PDF.") from error
    if number_of_pages == 0:
        raise ValueError("The PDF has no pages.")
    return reader


def parse_page_range(user_entry, number_of_pages):
    """
    Converts the page range entered by the user to page numbers.

    Args:
        user_entry (str): A page such as '3', a range such as '2-5', or nothing for the whole PDF.
        number_of_pages (int): The number of pages in the PDF.

    Returns:
        tuple[int, int]: The first and the last page, counting from 1.

    Raises:
        ValueError: If the entry is not a valid range for this PDF.
    """
    if not user_entry.strip():
        return 1, number_of_pages
    page_range = re.fullmatch(r"\s*(\d+)\s*(?:-\s*(\d+)\s*)?", user_entry)
    if page_range is None:
        raise ValueError("Please enter a page such as 3, or a range such as 2-5.")
    first_page = int(page_range[1])
    last_page = int(page_range[2] or first_page)
    if not 1 <= first_page <= last_page <= number_of_pages:
        raise ValueError(f"Please choose pages between 1 and {number_of_pages}, with the lowest page first.")
    return first_page, last_page


def clean_text(text):
    """
    Removes the line breaks of the page layout, which would sound like pauses in the middle of a sentence.

    Args:
        text (str): The text as it appears on the pages.

    Returns:
        str: The text in a single line.
    """
    # Put words back together that were split at the end of a line.
    text = re.sub(r"(?<=[a-z])-\s*\n\s*(?=[a-z])", "", text)
    return " ".join(text.split())


def extract_text(reader, first_page, last_page):
    """
    Extracts the text from a range of pages.

    Args:
        reader (PdfReader): The opened PDF.
        first_page (int): The first page, counting from 1.
        last_page (int): The last page, which is included.

    Returns:
        str: The text of the pages.

    Raises:
        ValueError: If the pages cannot be read or do not contain any text.
    """
    try:
        page_texts = [page.extract_text() for page in reader.pages[first_page - 1:last_page]]
    except PyPdfError as error:
        raise ValueError("The text of these pages could not be read.") from error
    text = clean_text("\n".join(page_texts))
    if not text:
        raise ValueError("No text was found on these pages. They may be scanned images.")
    return text


def create_speech_engine():
    """
    Creates the offline speech engine with a comfortable reading speed.

    Returns:
        pyttsx3.Engine: The speech engine.

    Raises:
        ValueError: If the computer has no speech engine.
    """
    try:
        engine = pyttsx3.init()
    except (ImportError, OSError, RuntimeError) as error:
        raise ValueError("No speech engine was found on this computer.") from error
    engine.setProperty("rate", WORDS_PER_MINUTE)
    return engine


def speak_text(text):
    """
    Reads the text aloud.

    Args:
        text (str): The text to read.
    """
    engine = create_speech_engine()
    engine.say(text)
    engine.runAndWait()


def save_audiobook(text, audio_path):
    """
    Saves the spoken text to an audio file.

    Args:
        text (str): The text to read.
        audio_path (Path): The audio file to create.

    Raises:
        ValueError: If the audio file could not be created.
        OSError: If an existing audio file cannot be replaced.
    """
    engine = create_speech_engine()
    # An older file would otherwise look like a success if the speech engine fails.
    audio_path.unlink(missing_ok=True)
    engine.save_to_file(text, str(audio_path))
    engine.runAndWait()
    # The speech engine does not always report a failure, so check that there is a file with sound in it.
    if not audio_path.exists() or audio_path.stat().st_size == 0:
        raise ValueError("The audio file could not be created.")


def ask_for_pdf():
    """
    Asks the user for a PDF.

    Returns:
        Path: The chosen PDF, or the sample if nothing was entered.
    """
    # Windows adds quotation marks around a path when it is copied from the file explorer.
    user_entry = input("Enter the path of the PDF, or press Enter to use the sample:\n").strip().strip('"')
    return Path(user_entry) if user_entry else SAMPLE_PDF


def ask_for_audio_path(pdf_path):
    """
    Asks the user where to save the audiobook, without replacing an existing file by accident.

    The default is the folder of this script, whichever folder it is started from.

    Args:
        pdf_path (Path): The PDF, which gives the audiobook its default name.

    Returns:
        Path: The audio file to create.
    """
    default_path = AUDIO_FOLDER / f"{pdf_path.stem}{AUDIO_EXTENSION}"
    while True:
        user_entry = input(
            f"Enter the audio file to create, "
            f"or press Enter for {default_path.name} in the {AUDIO_FOLDER.name} folder:\n"
        )
        user_entry = user_entry.strip().strip('"')
        audio_path = Path(user_entry) if user_entry else default_path
        if audio_path.suffix.lower() != AUDIO_EXTENSION:
            audio_path = audio_path.with_name(audio_path.name + AUDIO_EXTENSION)
        if not audio_path.parent.is_dir():
            print("That folder does not exist.")
        elif not audio_path.exists() or input(f"Replace {audio_path.name} (yes/no)?\n").strip().lower() == "yes":
            return audio_path


def convert_pdf():
    """
    Asks for a PDF and a page range, and reads the text aloud or saves it as an audio file.

    Raises:
        ValueError: If the PDF, the pages or the speech engine cannot be used.
        OSError: If the audio file cannot be written.
    """
    pdf_path = ask_for_pdf()
    reader = open_pdf(pdf_path)
    number_of_pages = len(reader.pages)
    print(f"{pdf_path.name} has {number_of_pages} page(s).")
    page_entry = input("Enter the pages to read, such as 3 or 2-5, or press Enter for all of them:\n")
    text = extract_text(reader, *parse_page_range(page_entry, number_of_pages))
    print(f"Found {len(text.split())} words.")

    if input("Type 'speak' to listen now, or 'save' to create an audio file:\n").strip().lower() == "speak":
        speak_text(text)
    else:
        audio_path = ask_for_audio_path(pdf_path)
        print("Creating the audiobook. This can take a while for a long PDF.")
        save_audiobook(text, audio_path)
        print(f"Saved as {audio_path}.")


if __name__ == "__main__":
    does_user_wish_to_continue = True

    while does_user_wish_to_continue:
        try:
            convert_pdf()
        except (OSError, ValueError) as conversion_error:
            print(conversion_error)
        does_user_wish_to_continue = input("Do you wish to continue (yes/no)?\n").strip().lower() in ("yes", "y")
    print("Goodbye!")
