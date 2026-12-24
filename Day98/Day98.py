import json
import os
import stat
import sys
from datetime import datetime
from pathlib import Path

from file_type_data import FILE_TYPES, OTHERS
from safety_checks import get_reason_to_avoid_subfolder, get_reason_to_leave_alone, get_reason_to_refuse

# Constants
LOG_FILE_NAME = ".folder_organiser_log.jsonl"
LONGEST_PATH = 259

# Actions written to the log.
FOLDER_CREATED = "folder created"
FOLDER_REMOVED = "folder removed"
MOVE = "move"
MOVE_FAILED = "move failed"
RESTORED = "restored"
MISSING = "missing"
FOLDER_ACTIONS = [FOLDER_CREATED, FOLDER_REMOVED]
FILE_ACTIONS = [MOVE, MOVE_FAILED, RESTORED, MISSING]

print("Day 98 - 100 Days of Code.")
print("Welcome to Folder Organiser.")


# Helper Functions
def does_user_agree(question):
    """
    Asks a question and accepts only a full yes.

    Args:
        question (str): Question to show.

    Returns:
        bool: True if the user typed yes, False otherwise.
    """
    return input(f"{question} Type 'yes' to go ahead:\n").strip().lower() == "yes"


def rename_file(source, destination):
    """
    Moves a file within the same drive. Windows refuses the rename if the destination exists, so nothing is overwritten.

    Args:
        source (Path): Current path of the file.
        destination (Path): New path of the file.

    Returns:
        str: Reason the file could not be moved, or None if it was moved.
    """
    try:
        os.rename(source, destination)
    except FileExistsError:
        return f"{destination.name} already exists there"
    except OSError as error:
        return error.strerror or str(error)
    return None


def show_problems(problems):
    """
    Prints the files that could not be moved.

    Args:
        problems (list): Pairs of file name and reason.
    """
    if problems:
        print(f"\n{len(problems)} file(s) could not be moved:")
        for name, reason in problems:
            print(f"  {name}: {reason}.")


# Log Functions
def add_to_log(log_file, action, **details):
    """
    Adds one line to the log and saves it straight away.

    Args:
        log_file (TextIO): Log file, open for appending.
        action (str): What happened.
        **details: Names of the folder and file involved.
    """
    record = {"time": datetime.now().isoformat(), "action": action, **details}
    # The line break comes first, so that a line cut short by a crash cannot spoil the next one.
    log_file.write(f"\n{json.dumps(record)}")
    log_file.flush()


def open_log(folder):
    """
    Opens the log of a folder for appending.

    Args:
        folder (Path): Folder being organised.

    Returns:
        TextIO: Open log file.
    """
    return open(folder / LOG_FILE_NAME, mode="a", encoding="utf-8")


def is_plain_file_name(name):
    """
    Checks that a value from the log is only a file name, and not a path to somewhere else.

    Args:
        name (object): Value from the log.

    Returns:
        bool: True if the value is a plain file name, False otherwise.
    """
    return isinstance(name, str) and name not in ["", ".", ".."] and not any(symbol in name for symbol in "\\/:\0")


def is_valid_record(record):
    """
    Checks that a line of the log is one this script could have written, as the file may have been edited.

    Args:
        record (object): Decoded line of the log.

    Returns:
        bool: True if the record can be trusted, False otherwise.
    """
    if not isinstance(record, dict) or record.get("folder") not in list(FILE_TYPES):
        return False
    if record.get("action") in FOLDER_ACTIONS:
        return True
    return (record.get("action") in FILE_ACTIONS and isinstance(record.get("run"), str)
            and is_plain_file_name(record.get("name")) and is_plain_file_name(record.get("new_name")))


def read_log(folder):
    """
    Works out from the log what can still be undone.

    Args:
        folder (Path): Folder that was organised.

    Returns:
        tuple: List of the moves not undone yet, oldest first, and list of the subfolders created by this script.
    """
    log_path = folder / LOG_FILE_NAME
    if not log_path.exists():
        return [], []

    moves = {}
    created_folders = []
    unreadable_lines = 0
    for line in log_path.read_text(encoding="utf-8", errors="replace").splitlines():
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except ValueError:
            record = None
        if not is_valid_record(record):
            unreadable_lines += 1
            continue

        subfolder_name = record["folder"]
        if record["action"] in FOLDER_ACTIONS:
            if subfolder_name in created_folders:
                created_folders.remove(subfolder_name)
            if record["action"] == FOLDER_CREATED:
                created_folders.append(subfolder_name)
            continue
        # A later move to the same place means that the earlier file is no longer there.
        place = (subfolder_name, record["new_name"].lower())
        moves.pop(place, None)
        if record["action"] == MOVE:
            moves[place] = record

    if unreadable_lines:
        print(f"{unreadable_lines} line(s) of the log could not be understood and were ignored.")
    return list(moves.values()), created_folders


# Organise Functions
def get_subfolder_name(file_name):
    """
    Finds the subfolder for a file from its extension.

    Args:
        file_name (str): Name of the file.

    Returns:
        str: Name of the subfolder.
    """
    extension = Path(file_name).suffix.lower()
    for subfolder_name, extensions in FILE_TYPES.items():
        if extension in extensions:
            return subfolder_name
    return OTHERS


def get_free_name(file_name, taken_names):
    """
    Adds a number to a file name if the name is already taken.

    Args:
        file_name (str): Name of the file.
        taken_names (set): Names already in the subfolder, in lower case.

    Returns:
        str: Name that is not taken.
    """
    stem, extension = os.path.splitext(file_name)
    free_name = file_name
    number = 1
    while free_name.lower() in taken_names:
        free_name = f"{stem} ({number}){extension}"
        number += 1
    return free_name


def build_plan(folder):
    """
    Decides where each file goes, without changing anything.

    Args:
        folder (Path): Folder to organise.

    Returns:
        tuple: List of the planned moves, and list of pairs of file name and reason for the files left alone.
    """
    taken_names = {}
    avoided_subfolders = {}
    for subfolder_name in FILE_TYPES:
        subfolder = folder / subfolder_name
        avoided_subfolders[subfolder_name] = get_reason_to_avoid_subfolder(subfolder)
        is_usable = subfolder.exists() and not avoided_subfolders[subfolder_name]
        taken_names[subfolder_name] = {name.lower() for name in os.listdir(subfolder)} if is_usable else set()

    plan = []
    left_alone = []
    for path in sorted(folder.iterdir()):
        if path.name == LOG_FILE_NAME or path.is_dir():
            continue
        subfolder_name = get_subfolder_name(path.name)
        new_name = get_free_name(path.name, taken_names[subfolder_name])
        reason = get_reason_to_leave_alone(path) or avoided_subfolders[subfolder_name]
        if not reason and len(str(folder / subfolder_name / new_name)) > LONGEST_PATH:
            reason = "its new path would be too long for Windows"
        if reason:
            left_alone.append((path.name, reason))
            continue
        taken_names[subfolder_name].add(new_name.lower())
        plan.append({"name": path.name, "folder": subfolder_name, "new_name": new_name})
    return plan, left_alone


def show_plan(folder, plan, left_alone):
    """
    Prints every planned move and every file that will be left alone.

    Args:
        folder (Path): Folder to organise.
        plan (list): Planned moves.
        left_alone (list): Pairs of file name and reason.
    """
    print(f"\nPlan for {folder}")
    for subfolder_name in FILE_TYPES:
        moves = [move for move in plan if move["folder"] == subfolder_name]
        if moves:
            print(f"\n{subfolder_name} ({len(moves)}):")
        for move in moves:
            new_name = f" -> {move['new_name']}" if move["new_name"] != move["name"] else ""
            print(f"  {move['name']}{new_name}")
    if left_alone:
        print(f"\nLeft alone ({len(left_alone)}):")
        for name, reason in left_alone:
            print(f"  {name}: {reason}.")
    print("\nExisting folders stay where they are.")


def move_file(folder, move, run, log_file):
    """
    Moves one file into its subfolder and logs it.

    Args:
        folder (Path): Folder being organised.
        move (dict): Planned move.
        run (str): Identifier shared by all the moves of this run.
        log_file (TextIO): Open log file.

    Returns:
        str: Reason the file could not be moved, or None if it was moved.
    """
    source = folder / move["name"]
    subfolder = folder / move["folder"]
    # Check again, as the folder may have changed while the plan was on the screen.
    problem = get_reason_to_leave_alone(source) or get_reason_to_avoid_subfolder(subfolder)
    if problem:
        return problem

    try:
        details = source.lstat()
        is_new_subfolder = not subfolder.exists()
        if is_new_subfolder:
            subfolder.mkdir()
    except OSError as error:
        return error.strerror or str(error)
    if is_new_subfolder:
        add_to_log(log_file, FOLDER_CREATED, folder=move["folder"])

    # Log the move before making it, so that it can be undone even if the script is stopped half-way.
    add_to_log(log_file, MOVE, run=run, size=details.st_size, modified=details.st_mtime_ns, **move)
    problem = rename_file(source, subfolder / move["new_name"])
    if problem:
        add_to_log(log_file, MOVE_FAILED, run=run, **move)
    return problem


def organise_folder(folder):
    """
    Shows the plan for a folder and moves the files if the user agrees.

    Args:
        folder (Path): Folder to organise.
    """
    plan, left_alone = build_plan(folder)
    show_plan(folder, plan, left_alone)
    if not plan:
        print("There are no files to organise.")
        return
    if not does_user_agree(f"\nMove {len(plan)} file(s)?"):
        print("Nothing was moved.")
        return

    run = datetime.now().isoformat()
    problems = []
    with open_log(folder) as log_file:
        for move in plan:
            problem = move_file(folder, move, run, log_file)
            if problem:
                problems.append((move["name"], problem))
    print(f"\nMoved {len(plan) - len(problems)} of {len(plan)} file(s).")
    show_problems(problems)
    print(f"The moves are logged in {LOG_FILE_NAME}. To put the files back, run this script again and choose 'undo'.")


# Undo Functions
def is_changed(folder, move):
    """
    Checks whether a file was changed after it was organised.

    Args:
        folder (Path): Folder that was organised.
        move (dict): Move from the log.

    Returns:
        bool: True if the file is there with a different size or time, False otherwise.
    """
    try:
        details = (folder / move["folder"] / move["new_name"]).lstat()
    except OSError:
        return False
    return (details.st_size, details.st_mtime_ns) != (move.get("size"), move.get("modified"))


def restore_file(folder, move, log_file):
    """
    Moves one file back to where it was and logs it.

    Args:
        folder (Path): Folder that was organised.
        move (dict): Move from the log.
        log_file (TextIO): Open log file.

    Returns:
        str: Reason the file could not be moved back, or None if it was moved back.
    """
    subfolder = folder / move["folder"]
    current_path = subfolder / move["new_name"]
    names = {"run": move["run"], "name": move["name"], "folder": move["folder"], "new_name": move["new_name"]}
    problem = get_reason_to_avoid_subfolder(subfolder)
    if problem:
        return problem

    try:
        details = current_path.lstat()
    except FileNotFoundError:
        add_to_log(log_file, MISSING, **names)
        return f"it is no longer in {move['folder']}"
    except OSError as error:
        return error.strerror or str(error)
    if not stat.S_ISREG(details.st_mode):
        return f"{move['new_name']} in {move['folder']} is no longer a file"

    problem = rename_file(current_path, folder / move["name"])
    if problem:
        return f"{problem}, so it stays in {move['folder']}"
    add_to_log(log_file, RESTORED, **names)
    return None


def remove_empty_subfolders(folder, created_folders, log_file):
    """
    Removes the subfolders created by this script that are now empty.

    Args:
        folder (Path): Folder that was organised.
        created_folders (list): Names of the subfolders created by this script.
        log_file (TextIO): Open log file.
    """
    for subfolder_name in created_folders:
        subfolder = folder / subfolder_name
        if get_reason_to_avoid_subfolder(subfolder):
            continue
        try:
            # This only ever removes an empty folder.
            subfolder.rmdir()
        except FileNotFoundError:
            pass
        except OSError:
            print(f"{subfolder_name} was kept, as it is in use or not empty.")
            continue
        add_to_log(log_file, FOLDER_REMOVED, folder=subfolder_name)


def undo_last_run(folder):
    """
    Shows what the last run moved and puts the files back if the user agrees.

    Args:
        folder (Path): Folder that was organised.
    """
    moves, created_folders = read_log(folder)
    if not moves:
        print("There is nothing to undo in this folder.")
        return

    last_moves = [move for move in moves if move["run"] == moves[-1]["run"]]
    print(f"\nFiles to put back in {folder}")
    for move in last_moves:
        note = " (changed since then, the changes are kept)" if is_changed(folder, move) else ""
        print(f"  {move['folder']}\\{move['new_name']} -> {move['name']}{note}")
    if not does_user_agree(f"\nPut back {len(last_moves)} file(s)?"):
        print("Nothing was moved.")
        return

    problems = []
    with open_log(folder) as log_file:
        for move in last_moves:
            problem = restore_file(folder, move, log_file)
            if problem:
                problems.append((move["name"], problem))
        remove_empty_subfolders(folder, created_folders, log_file)
    print(f"\nPut back {len(last_moves) - len(problems)} of {len(last_moves)} file(s).")
    show_problems(problems)


# Main Script
def main():
    """Asks for a folder, checks that it is safe, and then organises it or undoes the last run."""
    if os.name != "nt":
        print("This script relies on how Windows moves files, so it only runs on Windows.")
        return
    # Some file names cannot be shown in every terminal, which must not stop the script half-way.
    sys.stdout.reconfigure(errors="replace")

    # Windows adds quotes when a path is copied from File Explorer.
    folder = Path(input("Enter the full path of the folder:\n").strip().strip('"'))
    reason = get_reason_to_refuse(folder)
    if reason:
        print(f"This folder cannot be organised: {reason}.")
        return
    folder = folder.resolve()
    if (folder / LOG_FILE_NAME).is_symlink():
        print(f"This folder cannot be organised: {LOG_FILE_NAME} is a link.")
        return

    user_choice = input("Type 'organise' to sort the files or 'undo' to put them back:\n").strip().lower()
    try:
        if user_choice == "organise":
            organise_folder(folder)
        elif user_choice == "undo":
            undo_last_run(folder)
        else:
            print("That is not one of the choices. Nothing was moved.")
    except OSError as error:
        print(f"The script stopped because the folder or its log could not be used: {error}.")
        print("Any files already moved are in the log. Run the script again and choose 'undo' to put them back.")


if __name__ == "__main__":
    main()
