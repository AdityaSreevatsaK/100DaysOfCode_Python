import re
from getpass import getpass
from pathlib import Path

import pyttsx3
from pypdf import PdfReader
from pypdf.errors import DependencyError, PyPdfError

print("Day 91 - 100 Days of Code.")
print("Welcome to PDF to Audiobook Converter.")

day_folder = Path(__file__).parent
does_user_wish_to_continue = True


def open_pdf(pdf_path):
    """Opens a PDF, asking for the password if there is one."""
    reader = PdfReader(pdf_path)
    # Some PDFs are encrypted with an empty password, and open without asking for one.
    if reader.is_encrypted and not reader.decrypt(""):
        if not reader.decrypt(getpass("This PDF is protected. Enter the password:\n")):
            raise ValueError("The password is incorrect.")
    return reader


def read_pages(reader, page_entry):
    """Returns the text of a page such as 3, a range such as 2-5, or the whole PDF if nothing was entered."""
    number_of_pages = len(reader.pages)
    if page_entry == "":
        first_page, last_page = 1, number_of_pages
    elif re.fullmatch(r"\d+( *- *\d+)?", page_entry):
        page_numbers = page_entry.split("-")
        first_page, last_page = int(page_numbers[0]), int(page_numbers[-1])
    else:
        raise ValueError("Please enter a page such as 3, or a range such as 2-5.")
    if not 1 <= first_page <= last_page <= number_of_pages:
        raise ValueError(f"Please choose pages between 1 and {number_of_pages}, with the lowest page first.")

    text = ""
    for page in reader.pages[first_page - 1:last_page]:
        text += page.extract_text() + "\n"
    # Put words back together that were split at the end of a line.
    text = re.sub(r"(?<=[a-z])-\s*\n\s*(?=[a-z])", "", text)
    # The other line breaks would sound like pauses in the middle of a sentence.
    text = " ".join(text.split())
    if text == "":
        raise ValueError("No text was found on these pages. They may be scanned images.")
    return text


def choose_audio_path(pdf_path):
    """Asks where to save the audiobook, without replacing an existing file by accident."""
    default_path = day_folder / f"{pdf_path.stem}.wav"
    while True:
        user_entry = input(f"Enter the audio file to create, or press Enter for {default_path.name} "
                           f"in the {day_folder.name} folder:\n").strip().strip('"')
        audio_path = Path(user_entry) if user_entry else default_path
        if audio_path.suffix.lower() != ".wav":
            audio_path = Path(f"{audio_path}.wav")
        if not audio_path.parent.is_dir():
            print("That folder does not exist.")
        elif not audio_path.exists() or input(f"Replace {audio_path.name} (yes/no)?\n").strip().lower() == "yes":
            return audio_path


def read_aloud(text, audio_path=None):
    """Speaks the text, or saves the speech if there is an audio file to create."""
    engine = pyttsx3.init()
    engine.setProperty("rate", 170)
    if audio_path:
        # An older file would otherwise look like a success if the speech engine fails.
        audio_path.unlink(missing_ok=True)
        engine.save_to_file(text, str(audio_path))
    else:
        engine.say(text)
    engine.runAndWait()


while does_user_wish_to_continue:
    # Windows adds quotation marks around a path when it is copied from the file explorer.
    pdf_entry = input("Enter the path of the PDF, or press Enter to use the sample:\n").strip().strip('"')
    pdf_file = Path(pdf_entry) if pdf_entry else day_folder / "sample.pdf"
    try:
        pdf = open_pdf(pdf_file)
        print(f"{pdf_file.name} has {len(pdf.pages)} page(s).")
        pages = input("Enter the pages to read, such as 3 or 2-5, or press Enter for all of them:\n").strip()
        pdf_text = read_pages(pdf, pages)
        print(f"Found {len(pdf_text.split())} words.")

        if input("Type 'speak' to listen now, or 'save' to create an audio file:\n").strip().lower() == "speak":
            read_aloud(pdf_text)
        else:
            audio_file = choose_audio_path(pdf_file)
            print("Creating the audiobook. This can take a while for a long PDF.")
            read_aloud(pdf_text, audio_file)
            if audio_file.exists() and audio_file.stat().st_size > 0:
                print(f"Saved as {audio_file}.")
            else:
                print("The audio file could not be created.")
    except FileNotFoundError:
        print("That file does not exist.")
    except DependencyError:
        print("This type of encryption needs the 'cryptography' package.")
    except PyPdfError:
        print("The file is damaged or is not a PDF.")
    except (OSError, RuntimeError, ValueError) as error:
        print(error)
    does_user_wish_to_continue = input("Do you wish to continue (yes/no)?\n").strip().lower() in ("yes", "y")
print("Goodbye!")
