import math
from pathlib import Path
from random import shuffle
from time import monotonic
from tkinter import *

from typing_text_data import typing_passages

print("Day 86 - 100 Days of Code.")
print("Welcome to Typing Speed Test.")

BACKGROUND_COLOUR = "#FFF8E3"
TITLE_COLOUR = "#7E6363"
PL_FONT = "Palatino Linotype"
TEST_SECONDS = 60
BEST_SCORE_FILE = Path(__file__).parent / "best_score.txt"
sample_text = ""
start_time = None
timer = None

try:
    with open(BEST_SCORE_FILE, mode="r") as score_file:
        best_score = float(score_file.read())
except (FileNotFoundError, ValueError):
    best_score = 0.0


def start_new_test():
    """
        Method to show a new text and wait for the first key press.
    """
    global sample_text, start_time
    if timer is not None:
        window.after_cancel(timer)
    start_time = None
    # All the passages are used, so that even a fast typist does not run out of text.
    shuffle(typing_passages)
    sample_text = " ".join(typing_passages)

    sample_box.config(state=NORMAL)
    sample_box.delete("1.0", END)
    sample_box.insert("1.0", sample_text)
    sample_box.tag_add("next", "1.0")
    sample_box.config(state=DISABLED)
    typing_box.config(state=NORMAL)
    typing_box.delete("1.0", END)
    typing_box.focus()
    time_label.config(text=f"Time left: {TEST_SECONDS}")
    result_label.config(text="The timer starts when you press the first key.")


def check_typing(event):
    """
        Method to start the timer at the first key press and update the colours after every change.
    """
    global start_time
    if not typing_box.edit_modified():
        return
    # Tkinter only reports the next change once this flag has been reset.
    typing_box.edit_modified(False)
    typed_text = typing_box.get("1.0", "end-1c")
    if start_time is None:
        if typed_text == "":
            return
        start_time = monotonic()
        result_label.config(text="Keep going!")
        update_clock()

    for tag in ["correct", "wrong", "next"]:
        sample_box.tag_remove(tag, "1.0", END)
    for index, (expected, typed) in enumerate(zip(sample_text, typed_text)):
        if typed == expected:
            sample_box.tag_add("correct", f"1.{index}")
        else:
            sample_box.tag_add("wrong", f"1.{index}")
    next_character = f"1.{len(typed_text)}"
    sample_box.tag_add("next", next_character)
    sample_box.see(next_character)
    if len(typed_text) >= len(sample_text):
        finish_test()


def update_clock():
    """
        Method to show the time left and finish the test when it runs out.
    """
    global timer
    seconds_left = TEST_SECONDS - (monotonic() - start_time)
    if seconds_left > 0:
        time_label.config(text=f"Time left: {math.ceil(seconds_left)}")
        timer = window.after(100, update_clock)
    else:
        time_label.config(text="Time left: 0")
        finish_test()


def finish_test():
    """
        Method to stop the test, show the result and save the best score.
    """
    global best_score
    seconds = min(monotonic() - start_time, TEST_SECONDS)
    window.after_cancel(timer)
    typing_box.config(state=DISABLED)

    typed_text = typing_box.get("1.0", "end-1c")
    correct_characters = 0
    for expected, typed in zip(sample_text, typed_text):
        if typed == expected:
            correct_characters += 1
    # Five correct characters count as one word.
    words_per_minute = round(correct_characters / 5 * 60 / seconds, 1)
    accuracy = 0.0
    if typed_text != "":
        accuracy = round(correct_characters / len(typed_text) * 100, 1)
    result = f"Speed: {words_per_minute} words per minute | Accuracy: {accuracy}%"

    if words_per_minute > best_score:
        best_score = words_per_minute
        best_score_label.config(text=f"Best: {best_score} words per minute")
        result += "\nNew best score!"
        with open(BEST_SCORE_FILE, mode="w") as best_score_file:
            best_score_file.write(str(best_score))
    result_label.config(text=result)


window = Tk()
window.title("Typing Speed Test.")
window.config(padx=40, pady=30, bg=BACKGROUND_COLOUR)

title_label = Label(text="Typing Speed Test", font=(PL_FONT, 24, "bold"), bg=BACKGROUND_COLOUR, fg=TITLE_COLOUR)
title_label.grid(row=0, column=0, columnspan=2)

time_label = Label(font=(PL_FONT, 13, "bold"), bg=BACKGROUND_COLOUR, fg=TITLE_COLOUR)
time_label.grid(row=1, column=0, sticky="w")

best_score_label = Label(text=f"Best: {best_score} words per minute", font=(PL_FONT, 13, "bold"),
                         bg=BACKGROUND_COLOUR, fg=TITLE_COLOUR)
best_score_label.grid(row=1, column=1, sticky="e")

sample_box = Text(width=65, height=6, font=(PL_FONT, 15), wrap=WORD, padx=10, pady=10)
sample_box.tag_config("correct", foreground="#1B7A3D")
sample_box.tag_config("wrong", foreground="#B80000", background="#FFD6D6")
sample_box.tag_config("next", background="#F3D7A2")
sample_box.grid(row=2, column=0, columnspan=2, pady=10)

typing_box = Text(width=65, height=4, font=(PL_FONT, 15), wrap=WORD, padx=10, pady=10)
typing_box.grid(row=3, column=0, columnspan=2, pady=10)
typing_box.bind("<<Modified>>", check_typing)
# Pasting the text would not be much of a typing test.
typing_box.bind("<<Paste>>", lambda event: "break")

result_label = Label(font=(PL_FONT, 13, "bold"), bg=BACKGROUND_COLOUR, fg=TITLE_COLOUR)
result_label.grid(row=4, column=0, columnspan=2, pady=10)

restart_button = Button(text="Restart", font=(PL_FONT, 13, "bold"), bg="white", command=start_new_test)
restart_button.grid(row=5, column=0, columnspan=2)

start_new_test()
window.mainloop()
