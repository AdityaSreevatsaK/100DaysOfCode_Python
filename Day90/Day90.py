from tkinter import *
from tkinter import filedialog, messagebox

print("Day 90 - 100 Days of Code.")
print("Welcome to Disappearing Text App.")

BACKGROUND_COLOUR = "#EEF5FF"
TEXT_COLOUR = "#1D2B53"
WARNING_COLOUR = "#B80000"
FADING_COLOURS = [TEXT_COLOUR, "#4A5575", "#778098", "#A5AABA", "#D2D5DD"]
PL_FONT = "Palatino Linotype"
START_MESSAGE = "Start typing. If you stop, your words will disappear."
time_limit = 5
timer = None


def restart_countdown(event):
    """
        Method to restart the countdown every time the text changes.
    """
    global time_limit
    if not writing_area.edit_modified():
        return
    # Tkinter only reports the next change once this flag has been reset.
    writing_area.edit_modified(False)
    stop_countdown()
    if writing_area.get("1.0", "end-1c") == "":
        return

    try:
        new_time_limit = int(time_limit_text.get())
    except ValueError:
        new_time_limit = 0
    if 2 <= new_time_limit <= 60:
        time_limit = new_time_limit
    else:
        time_limit_text.set(str(time_limit))
    count_down(time_limit)


def stop_countdown():
    """
        Method to stop the countdown and bring back the normal text colour.
    """
    if timer is not None:
        window.after_cancel(timer)
    writing_area.config(fg=TEXT_COLOUR)
    message_label.config(text=START_MESSAGE, fg=TEXT_COLOUR)


def count_down(seconds_left):
    """
        Method to fade the text every second, and clear it when the time is up.
    """
    global timer
    if seconds_left > 0:
        seconds_passed = time_limit - seconds_left
        writing_area.config(fg=FADING_COLOURS[seconds_passed * len(FADING_COLOURS) // time_limit])
        message_label.config(text=f"Keep typing! Seconds left: {seconds_left}")
        if seconds_left <= 2:
            message_label.config(fg=WARNING_COLOUR)
        timer = window.after(1000, count_down, seconds_left - 1)
    else:
        writing_area.delete("1.0", END)
        # Clearing the text is not typing, so it must not count as a change.
        writing_area.edit_modified(False)
        writing_area.config(fg=TEXT_COLOUR)
        message_label.config(text="Your words have disappeared. Start again!", fg=WARNING_COLOUR)


def save_text():
    """
        Method to save the text to a file. The countdown stays paused until the user types again.
    """
    text = writing_area.get("1.0", "end-1c")
    if text.strip() == "":
        messagebox.showinfo(title="Nothing to save.", message="Please write something first.")
        return

    # Without this, the text could disappear while the user picks a file name.
    stop_countdown()
    message_label.config(text="Paused. The countdown restarts when you type.")
    file_path = filedialog.asksaveasfilename(title="Save your text", defaultextension=".txt",
                                             filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
    if not file_path:
        return
    try:
        with open(file_path, mode="w", encoding="utf-8") as text_file:
            text_file.write(text)
    except OSError as error:
        messagebox.showerror(title="Not saved.", message=f"The text could not be saved.\n{error}")
    else:
        messagebox.showinfo(title="Saved.", message=f"Saved as {file_path}.")


window = Tk()
window.title("Disappearing Text App.")
window.config(padx=40, pady=30, bg=BACKGROUND_COLOUR)

title_label = Label(text="Disappearing Text App", font=(PL_FONT, 24, "bold"), bg=BACKGROUND_COLOUR, fg=TEXT_COLOUR)
title_label.grid(row=0, column=0, columnspan=3)

message_label = Label(text=START_MESSAGE, font=(PL_FONT, 12, "bold"), bg=BACKGROUND_COLOUR, fg=TEXT_COLOUR)
message_label.grid(row=1, column=0, columnspan=3, pady=10)

writing_area = Text(width=70, height=16, font=(PL_FONT, 14), wrap=WORD, padx=15, pady=15, bg="white", fg=TEXT_COLOUR)
writing_area.grid(row=2, column=0, columnspan=3, pady=10)
writing_area.bind("<<Modified>>", restart_countdown)
writing_area.focus()

time_limit_label = Label(text="Seconds before the text disappears:", font=(PL_FONT, 12, "bold"),
                         bg=BACKGROUND_COLOUR, fg=TEXT_COLOUR)
time_limit_label.grid(row=3, column=0, sticky="e")

time_limit_text = StringVar(value=str(time_limit))
time_limit_box = Spinbox(from_=2, to=60, width=4, font=(PL_FONT, 12, "bold"), textvariable=time_limit_text)
time_limit_box.grid(row=3, column=1, sticky="w", padx=10)

save_button = Button(text="Save", font=(PL_FONT, 12, "bold"), bg="white", width=12, command=save_text)
save_button.grid(row=3, column=2, sticky="e")

window.mainloop()
