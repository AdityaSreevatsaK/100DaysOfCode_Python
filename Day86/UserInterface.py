import math
from pathlib import Path
from time import monotonic
from tkinter import *

from typing_speed_functions import (calculate_accuracy, calculate_words_per_minute, create_sample_text,
                                    get_correct_characters, read_best_score, save_best_score)
from typing_text_data import typing_passages

BACKGROUND_COLOUR = "#FFF8E3"
TITLE_COLOUR = "#7E6363"
CORRECT_COLOUR = "#1B7A3D"
WRONG_COLOUR = "#B80000"
WRONG_BACKGROUND_COLOUR = "#FFD6D6"
NEXT_CHARACTER_COLOUR = "#F3D7A2"
TITLE_FONT = ("Palatino Linotype", 24, "bold")
LABEL_FONT = ("Palatino Linotype", 13, "bold")
TEXT_FONT = ("Palatino Linotype", 15, "normal")
TEXT_WIDTH = 65
TEST_DURATION_SECONDS = 60
CLOCK_INTERVAL_MILLISECONDS = 100
BEST_SCORE_FILE = Path(__file__).parent / "best_score.txt"
CORRECT_TAG = "correct"
WRONG_TAG = "wrong"
NEXT_TAG = "next"


class UserInterface:

    def __init__(self):
        self.sample_text = ""
        self.start_time = None
        self.clock = None
        self.best_score = read_best_score(BEST_SCORE_FILE)

        self.window = Tk()
        self.window.title("Typing Speed Test.")
        self.window.config(padx=40, pady=30, bg=BACKGROUND_COLOUR)

        self.title_label = Label(text="Typing Speed Test", font=TITLE_FONT, bg=BACKGROUND_COLOUR, fg=TITLE_COLOUR)
        self.title_label.grid(row=0, column=0, columnspan=2)

        self.time_label = Label(font=LABEL_FONT, bg=BACKGROUND_COLOUR, fg=TITLE_COLOUR)
        self.time_label.grid(row=1, column=0, sticky="w")

        self.best_score_label = Label(font=LABEL_FONT, bg=BACKGROUND_COLOUR, fg=TITLE_COLOUR)
        self.best_score_label.grid(row=1, column=1, sticky="e")

        self.sample_box = Text(width=TEXT_WIDTH, height=6, font=TEXT_FONT, wrap=WORD, padx=10, pady=10)
        self.sample_box.tag_config(CORRECT_TAG, foreground=CORRECT_COLOUR)
        self.sample_box.tag_config(WRONG_TAG, foreground=WRONG_COLOUR, background=WRONG_BACKGROUND_COLOUR)
        self.sample_box.tag_config(NEXT_TAG, background=NEXT_CHARACTER_COLOUR)
        self.sample_box.grid(row=2, column=0, columnspan=2, pady=10)

        self.typing_box = Text(width=TEXT_WIDTH, height=4, font=TEXT_FONT, wrap=WORD, padx=10, pady=10)
        self.typing_box.grid(row=3, column=0, columnspan=2, pady=10)
        self.typing_box.bind("<<Modified>>", self.handle_typing)
        # Pasting the text would not be much of a typing test.
        self.typing_box.bind("<<Paste>>", lambda event: "break")

        self.result_label = Label(font=LABEL_FONT, bg=BACKGROUND_COLOUR, fg=TITLE_COLOUR)
        self.result_label.grid(row=4, column=0, columnspan=2, pady=10)

        self.restart_button = Button(text="Restart", font=LABEL_FONT, bg="white", command=self.start_new_test)
        self.restart_button.grid(row=5, column=0, columnspan=2)

        self.start_new_test()

    def start_new_test(self):
        """
        Method to show a new text and wait for the first key press.
        """
        if self.clock is not None:
            self.window.after_cancel(self.clock)
            self.clock = None
        self.start_time = None
        self.sample_text = create_sample_text(typing_passages)

        self.sample_box.config(state=NORMAL)
        self.sample_box.delete("1.0", END)
        self.sample_box.insert("1.0", self.sample_text)
        self.sample_box.config(state=DISABLED)
        self.typing_box.config(state=NORMAL)
        self.typing_box.delete("1.0", END)
        self.typing_box.focus()

        self.highlight_characters([])
        self.time_label.config(text=f"Time left: {TEST_DURATION_SECONDS}")
        self.best_score_label.config(text=f"Best: {self.best_score} words per minute")
        self.result_label.config(text="The timer starts when you press the first key.")

    def get_typed_text(self):
        """
        Method to get the typed text, without the empty line that Tkinter adds at the end.
        """
        return self.typing_box.get("1.0", "end-1c")

    def get_elapsed_seconds(self):
        """
        Method to get the time since the first key press, up to the length of the test.
        """
        return min(monotonic() - self.start_time, TEST_DURATION_SECONDS)

    def handle_typing(self, _):
        """
        Method to start the timer at the first key press and update the colours after every change.
        """
        if not self.typing_box.edit_modified():
            return
        # Tkinter only reports the next change once this flag has been reset.
        self.typing_box.edit_modified(False)

        typed_text = self.get_typed_text()
        if self.start_time is None:
            if not typed_text:
                return
            self.start_time = monotonic()
            self.result_label.config(text="Keep going!")
            self.update_clock()
        self.highlight_characters(get_correct_characters(self.sample_text, typed_text))
        if len(typed_text) >= len(self.sample_text):
            self.finish_test()

    def highlight_characters(self, correct_characters):
        """
        Method to colour the correct and wrong characters, and to mark the next one to type.
        """
        for tag in (CORRECT_TAG, WRONG_TAG, NEXT_TAG):
            self.sample_box.tag_remove(tag, "1.0", END)
        for index, is_correct in enumerate(correct_characters):
            self.sample_box.tag_add(CORRECT_TAG if is_correct else WRONG_TAG, f"1.{index}")
        next_character = f"1.{len(correct_characters)}"
        self.sample_box.tag_add(NEXT_TAG, next_character)
        self.sample_box.see(next_character)

    def update_clock(self):
        """
        Method to show the time left and finish the test when it runs out.
        """
        seconds_left = TEST_DURATION_SECONDS - self.get_elapsed_seconds()
        self.time_label.config(text=f"Time left: {math.ceil(seconds_left)}")
        if seconds_left > 0:
            self.clock = self.window.after(CLOCK_INTERVAL_MILLISECONDS, self.update_clock)
        else:
            self.finish_test()

    def finish_test(self):
        """
        Method to stop the test, show the result and keep the best score.
        """
        elapsed_seconds = self.get_elapsed_seconds()
        self.window.after_cancel(self.clock)
        self.clock = None
        self.typing_box.config(state=DISABLED)

        correct_characters = get_correct_characters(self.sample_text, self.get_typed_text())
        words_per_minute = calculate_words_per_minute(sum(correct_characters), elapsed_seconds)
        result = f"Speed: {words_per_minute} words per minute | Accuracy: {calculate_accuracy(correct_characters)}%"
        if words_per_minute > self.best_score:
            self.best_score = words_per_minute
            self.best_score_label.config(text=f"Best: {self.best_score} words per minute")
            result += "\nNew best score!"
            if not save_best_score(BEST_SCORE_FILE, self.best_score):
                result += " It could not be saved for next time."
        self.result_label.config(text=result)
