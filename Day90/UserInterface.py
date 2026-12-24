import math
from pathlib import Path
from time import monotonic
from tkinter import *
from tkinter import filedialog, messagebox

from fading_text_functions import calculate_remaining_share, get_faded_colour, parse_time_limit

BACKGROUND_COLOUR = "#EEF5FF"
PAPER_COLOUR = "#FFFFFF"
TEXT_COLOUR = "#1D2B53"
WARNING_COLOUR = "#B80000"
TITLE_FONT = ("Palatino Linotype", 24, "bold")
LABEL_FONT = ("Palatino Linotype", 12, "bold")
TEXT_FONT = ("Palatino Linotype", 14, "normal")
DEFAULT_TIME_LIMIT = 5
MINIMUM_TIME_LIMIT = 2
MAXIMUM_TIME_LIMIT = 60
CLOCK_INTERVAL_MILLISECONDS = 100
WAITING_MESSAGE = "Start typing. If you stop, your words will disappear."


class UserInterface:

    def __init__(self):
        self.time_limit = DEFAULT_TIME_LIMIT
        self.last_change_time = None
        self.clock = None

        self.window = Tk()
        self.window.title("Disappearing Text App.")
        self.window.config(padx=40, pady=30, bg=BACKGROUND_COLOUR)

        self.title_label = Label(text="Disappearing Text App", font=TITLE_FONT, bg=BACKGROUND_COLOUR, fg=TEXT_COLOUR)
        self.title_label.grid(row=0, column=0, columnspan=3)

        self.message_label = Label(text=WAITING_MESSAGE, font=LABEL_FONT, bg=BACKGROUND_COLOUR, fg=TEXT_COLOUR)
        self.message_label.grid(row=1, column=0, columnspan=3, pady=10)

        self.writing_area = Text(width=70, height=16, font=TEXT_FONT, wrap=WORD, padx=15, pady=15, bg=PAPER_COLOUR,
                                 fg=TEXT_COLOUR)
        self.writing_area.grid(row=2, column=0, columnspan=3, pady=10)
        self.writing_area.bind("<<Modified>>", self.handle_change)
        self.writing_area.focus()

        self.time_limit_label = Label(text="Seconds before the text disappears:", font=LABEL_FONT,
                                      bg=BACKGROUND_COLOUR, fg=TEXT_COLOUR)
        self.time_limit_label.grid(row=3, column=0, sticky="e")

        self.time_limit_entry = StringVar(value=str(DEFAULT_TIME_LIMIT))
        self.time_limit_entry.trace_add("write", self.update_time_limit)
        self.time_limit_box = Spinbox(from_=MINIMUM_TIME_LIMIT, to=MAXIMUM_TIME_LIMIT, width=4, font=LABEL_FONT,
                                      textvariable=self.time_limit_entry)
        self.time_limit_box.grid(row=3, column=1, sticky="w", padx=10)

        self.save_button = Button(text="Save", font=LABEL_FONT, bg="white", width=12, command=self.save_text)
        self.save_button.grid(row=3, column=2, sticky="e")

    def get_text(self):
        """
        Method to get the text, without the empty line that Tkinter adds at the end.
        """
        return self.writing_area.get("1.0", "end-1c")

    def update_time_limit(self, *_):
        """
        Method to use the new time limit. An incomplete or invalid entry keeps the current one.
        """
        time_limit = parse_time_limit(self.time_limit_entry.get(), MINIMUM_TIME_LIMIT, MAXIMUM_TIME_LIMIT)
        if time_limit is not None:
            self.time_limit = time_limit

    def handle_change(self, _):
        """
        Method to restart the countdown every time the text changes.
        """
        if not self.writing_area.edit_modified():
            return
        # Tkinter only reports the next change once this flag has been reset.
        self.writing_area.edit_modified(False)
        self.stop_countdown()
        if self.get_text():
            self.last_change_time = monotonic()
            self.update_countdown()

    def stop_countdown(self):
        """
        Method to stop the countdown and bring back the normal text colour.
        """
        if self.clock is not None:
            self.window.after_cancel(self.clock)
            self.clock = None
        self.writing_area.config(fg=TEXT_COLOUR)
        self.message_label.config(text=WAITING_MESSAGE, fg=TEXT_COLOUR)

    def update_countdown(self):
        """
        Method to fade the text as the time runs out, and clear it at the end.
        """
        remaining_share = calculate_remaining_share(monotonic() - self.last_change_time, self.time_limit)
        if remaining_share == 0:
            self.clear_text()
            return
        self.writing_area.config(fg=get_faded_colour(TEXT_COLOUR, PAPER_COLOUR, remaining_share))
        self.message_label.config(text=f"Keep typing! Seconds left: {math.ceil(remaining_share * self.time_limit)}",
                                  fg=get_faded_colour(TEXT_COLOUR, WARNING_COLOUR, remaining_share))
        self.clock = self.window.after(CLOCK_INTERVAL_MILLISECONDS, self.update_countdown)

    def clear_text(self):
        """
        Method to make the text disappear.
        """
        self.clock = None
        self.writing_area.delete("1.0", END)
        # Clearing the text is not typing, so it must not count as a change.
        self.writing_area.edit_modified(False)
        self.stop_countdown()
        self.message_label.config(text="Your words have disappeared. Start again!", fg=WARNING_COLOUR)

    def save_text(self):
        """
        Method to save the text to a file. The countdown stays paused until the next change.
        """
        text = self.get_text()
        if not text.strip():
            messagebox.showinfo(title="Nothing to save.", message="Please write something first.")
            return
        # The countdown would otherwise keep running, and clear the text while the user picks a file name.
        self.stop_countdown()
        self.message_label.config(text="Paused. The countdown restarts when you type.")
        file_path = filedialog.asksaveasfilename(title="Save your text", defaultextension=".txt",
                                                 filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if not file_path:
            return
        try:
            Path(file_path).write_text(text, encoding="utf-8")
        except OSError as error:
            messagebox.showerror(title="Not saved.", message=f"The text could not be saved.\n{error}")
        else:
            messagebox.showinfo(title="Saved.", message=f"Saved as {Path(file_path).name}.")
