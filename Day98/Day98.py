import json
import os
import sys
from datetime import datetime
from pathlib import Path

from file_type_data import FILE_TYPES
from safety_checks import get_reason_to_avoid_subfolder, get_reason_to_leave_alone, get_reason_to_refuse

print("Day 98 - 100 Days of Code.")
print("Welcome to Folder Organiser.")

LOG_FILE_NAME = ".folder_organiser_log.jsonl"
# Some file names cannot be shown in every terminal, which must not stop the script half-way.
sys.stdout.reconfigure(errors="replace")


def move_file(source, destination):
    """Moves a file and returns the problem, if any. Windows refuses to overwrite a file when renaming."""
    try:
        os.rename(source, destination)
    except FileExistsError:
        return f"{destination.name} already exists there"
    except OSError as error:
        return error.strerror or str(error) or "Windows gave no reason"
    return None


def show_problems(problems):
    """Prints the files that could not be moved."""
    if problems:
        print(f"\n{len(problems)} file(s) could not be moved:")
        for problem in problems:
            print(f"  {problem}.")


def add_to_log(log_file, action, move):
    """Adds one line to the log and saves it straight away."""
    record = {**move, "time": datetime.now().isoformat(), "action": action}
    # The line break comes first, so that a line cut short by a crash cannot spoil the next one.
    log_file.write(f"\n{json.dumps(record)}")
    log_file.flush()


def is_file_name(name):
    """Checks that a name from the log is only a name, and not a path to another folder."""
    return isinstance(name, str) and name not in ("", ".", "..") and not any(symbol in name for symbol in "\\/:\0")


def read_last_run(folder):
    """Returns the moves of the last run that were not undone yet."""
    log_path = folder / LOG_FILE_NAME
    if not log_path.exists():
        return []

    moves = {}
    for line in log_path.read_text(encoding="utf-8", errors="replace").splitlines():
        if line == "":
            continue
        try:
            record = json.loads(line)
            is_valid = (record["folder"] in FILE_TYPES and is_file_name(record["name"])
                        and is_file_name(record["new_name"]))
        except (ValueError, KeyError, TypeError):
            is_valid = False
        if not is_valid:
            print("A line of the log could not be understood and was ignored.")
            continue
        # Any later line about the same place means that the earlier move is over.
        place = (record["folder"], record["new_name"].lower())
        moves.pop(place, None)
        if record.get("action") == "move":
            moves[place] = record

    moves = list(moves.values())
    return [move for move in moves if move.get("run") == moves[-1].get("run")]


def get_subfolder_name(path):
    """Finds the subfolder for a file from its extension."""
    for subfolder_name, extensions in FILE_TYPES.items():
        if path.suffix.lower() in extensions:
            return subfolder_name
    return "Others"


def make_plan(folder):
    """Decides where each file goes, without changing anything. Also returns the files to leave alone."""
    plan = []
    left_alone = []
    planned_paths = set()
    for path in sorted(folder.iterdir()):
        if path.is_dir() or path.name == LOG_FILE_NAME:
            continue
        subfolder = folder / get_subfolder_name(path)
        reason = get_reason_to_leave_alone(path) or get_reason_to_avoid_subfolder(subfolder)
        if reason:
            left_alone.append(f"{path.name}: {reason}")
            continue

        # Add a number to the name if it is already taken.
        new_path = subfolder / path.name
        number = 1
        while os.path.lexists(new_path) or new_path in planned_paths:
            new_path = subfolder / f"{path.stem} ({number}){path.suffix}"
            number += 1
        if len(str(new_path)) > 259:
            left_alone.append(f"{path.name}: its new path would be too long for Windows")
            continue
        planned_paths.add(new_path)
        plan.append({"name": path.name, "folder": subfolder.name, "new_name": new_path.name})
    return plan, left_alone


def show_plan(folder, plan, left_alone):
    """Prints every planned move and every file that will be left alone."""
    print(f"\nPlan for {folder}")
    for subfolder_name in FILE_TYPES:
        moves = [move for move in plan if move["folder"] == subfolder_name]
        if moves:
            print(f"\n{subfolder_name} ({len(moves)}):")
        for move in moves:
            if move["name"] == move["new_name"]:
                print(f"  {move['name']}")
            else:
                print(f"  {move['name']} -> {move['new_name']}")
    if left_alone:
        print(f"\nLeft alone ({len(left_alone)}):")
        for file_and_reason in left_alone:
            print(f"  {file_and_reason}.")
    print("\nExisting folders stay where they are.")


def organise_folder(folder):
    """Shows the plan for a folder, and moves the files if the user types yes."""
    plan, left_alone = make_plan(folder)
    show_plan(folder, plan, left_alone)
    if not plan:
        print("There are no files to organise.")
        return
    if input(f"\nMove {len(plan)} file(s)? Type 'yes' to go ahead:\n").strip().lower() != "yes":
        print("Nothing was moved.")
        return

    run = datetime.now().isoformat()
    new_folders = []
    problems = []
    with open(folder / LOG_FILE_NAME, mode="a", encoding="utf-8") as log_file:
        for move in plan:
            source = folder / move["name"]
            subfolder = folder / move["folder"]
            # Check again, as the folder may have changed while the plan was on the screen.
            problem = get_reason_to_leave_alone(source) or get_reason_to_avoid_subfolder(subfolder)
            if not problem:
                if not subfolder.exists():
                    subfolder.mkdir()
                    new_folders.append(subfolder.name)
                move["run"] = run
                move["modified"] = source.stat().st_mtime_ns
                move["is_new_folder"] = subfolder.name in new_folders
                # Log the move before making it, so that it can be undone even if the script is stopped half-way.
                add_to_log(log_file, "move", move)
                problem = move_file(source, subfolder / move["new_name"])
                if problem:
                    add_to_log(log_file, "move failed", move)
            if problem:
                problems.append(f"{move['name']}: {problem}")
    print(f"\nMoved {len(plan) - len(problems)} of {len(plan)} file(s).")
    show_problems(problems)
    print(f"The moves are logged in {LOG_FILE_NAME}. To put the files back, run this script again and choose 'undo'.")


def put_file_back(folder, move, log_file):
    """Moves one file back to where it was, and returns the problem, if any."""
    path = folder / move["folder"] / move["new_name"]
    problem = get_reason_to_avoid_subfolder(path.parent)
    if problem:
        return problem
    if not path.exists():
        add_to_log(log_file, "missing", move)
        return f"it is no longer in {move['folder']}"
    if path.is_symlink() or not path.is_file():
        return f"{move['new_name']} in {move['folder']} is no longer a file"

    problem = move_file(path, folder / move["name"])
    if problem:
        return f"{problem}, so it stays in {move['folder']}"
    add_to_log(log_file, "restored", move)
    return None


def undo_last_run(folder):
    """Shows what the last run moved, and puts the files back if the user types yes."""
    moves = read_last_run(folder)
    if not moves:
        print("There is nothing to undo in this folder.")
        return

    print(f"\nFiles to put back in {folder}")
    for move in moves:
        path = folder / move["folder"] / move["new_name"]
        note = ""
        if path.exists() and path.stat().st_mtime_ns != move.get("modified"):
            note = " (changed since then, the changes are kept)"
        print(f"  {move['folder']}\\{move['new_name']} -> {move['name']}{note}")
    if input(f"\nPut back {len(moves)} file(s)? Type 'yes' to go ahead:\n").strip().lower() != "yes":
        print("Nothing was moved.")
        return

    problems = []
    with open(folder / LOG_FILE_NAME, mode="a", encoding="utf-8") as log_file:
        for move in moves:
            problem = put_file_back(folder, move, log_file)
            if problem:
                problems.append(f"{move['name']}: {problem}")

    for subfolder_name in {move["folder"] for move in moves if move.get("is_new_folder")}:
        subfolder = folder / subfolder_name
        if subfolder.exists() and not get_reason_to_avoid_subfolder(subfolder):
            try:
                # This only ever removes an empty folder.
                subfolder.rmdir()
            except OSError:
                print(f"{subfolder_name} was kept, as it is in use or not empty.")
    print(f"\nPut back {len(moves) - len(problems)} of {len(moves)} file(s).")
    show_problems(problems)


# Windows adds quotes when a path is copied from File Explorer.
chosen_folder = Path(input("Enter the full path of the folder:\n").strip().strip('"'))
reason_to_refuse = get_reason_to_refuse(chosen_folder)
if reason_to_refuse:
    print(f"This folder cannot be organised: {reason_to_refuse}.")
elif (chosen_folder / LOG_FILE_NAME).is_symlink():
    print(f"This folder cannot be organised: {LOG_FILE_NAME} is a link.")
else:
    chosen_folder = chosen_folder.resolve()
    user_choice = input("Type 'organise' to sort the files or 'undo' to put them back:\n").strip().lower()
    try:
        if user_choice == "organise":
            organise_folder(chosen_folder)
        elif user_choice == "undo":
            undo_last_run(chosen_folder)
        else:
            print("That is not one of the choices. Nothing was moved.")
    except OSError as error:
        print(f"The script stopped because the folder or its log could not be used: {error}.")
        print("Any files already moved are in the log. Run the script again and choose 'undo' to put them back.")
