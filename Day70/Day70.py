import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from GitRunner import GitRunner
from git_commands_data import git_commands

# Folders inside the workspace. The bare repository stands in for GitHub.
MY_FOLDER = "my-recipes"
FRIEND_FOLDER = "friend-recipes"
REMOTE_FOLDER = "hub.git"

RECIPE_FILE = "pancakes.txt"
SECRET_FILE = "secret_ingredient.txt"
RECIPE = "Pancakes\n- 2 eggs\n- 200 g flour\n- 300 ml milk\n"

print("Day 70 - 100 Days of Code.")
print("Welcome to Git and Version Control.")


def write_file(git, folder, file_name, text):
    """
    Writes a file in the workspace and prints its new content.

    Args:
        git (GitRunner): The runner that knows the workspace.
        folder (str): The folder inside the workspace.
        file_name (str): The name of the file.
        text (str): The new content of the file.
    """
    (git.workspace / folder / file_name).write_text(text, encoding="utf-8", newline="\n")
    print(f"\n[{folder}] {file_name} now contains:\n{text.rstrip()}")


def set_identity(git, folder, name, email):
    """
    Sets the name and email for the commits of one repository only.

    Args:
        git (GitRunner): The runner for the Git commands.
        folder (str): The folder of the repository.
        name (str): The made-up name of the author.
        email (str): The made-up email of the author.
    """
    git.run(folder, "config", "user.name", name)
    git.run(folder, "config", "user.email", email)


def start_repository(git):
    """
    Creates a repository. Git keeps the history in a hidden .git folder, and signs each commit with a name and email.

    Args:
        git (GitRunner): The runner for the Git commands.
    """
    (git.workspace / MY_FOLDER).mkdir()
    git.run(MY_FOLDER, "init", "--initial-branch=main")
    set_identity(git, MY_FOLDER, name="Sample Learner", email="learner@example.com")
    git.run(MY_FOLDER, "status")


def make_first_commit(git):
    """
    Saves a file in two moves. "add" puts it in the staging area, and "commit" stores what is staged in the history.

    Args:
        git (GitRunner): The runner for the Git commands.
    """
    write_file(git, MY_FOLDER, RECIPE_FILE, RECIPE)
    git.run(MY_FOLDER, "status", "--short")
    git.run(MY_FOLDER, "add", RECIPE_FILE)
    git.run(MY_FOLDER, "status", "--short")
    git.run(MY_FOLDER, "commit", "-m", "Add the pancake recipe")


def compare_versions(git):
    """
    Compares versions. "diff" shows the lines removed (-) and added (+), and "log" lists the commits, newest first.

    Args:
        git (GitRunner): The runner for the Git commands.
    """
    write_file(git, MY_FOLDER, RECIPE_FILE, RECIPE.replace("2 eggs", "3 eggs"))
    git.run(MY_FOLDER, "diff")
    git.run(MY_FOLDER, "add", RECIPE_FILE)
    git.run(MY_FOLDER, "commit", "-m", "Use three eggs")
    git.run(MY_FOLDER, "log", "--oneline")


def restore_file(git):
    """
    Rescues a file that was spoiled by mistake. "restore" brings back the last saved version of the file.

    Args:
        git (GitRunner): The runner for the Git commands.
    """
    write_file(git, MY_FOLDER, RECIPE_FILE, "The cat walked over the keyboard.\n")
    git.run(MY_FOLDER, "status", "--short")
    git.run(MY_FOLDER, "restore", RECIPE_FILE)
    git.run(MY_FOLDER, "status")
    print(f"\n[{MY_FOLDER}] {RECIPE_FILE} is back:")
    print((git.workspace / MY_FOLDER / RECIPE_FILE).read_text(encoding="utf-8").rstrip())


def ignore_file(git):
    """
    Keeps a private file out of the history. Git does not track the files listed in .gitignore.

    Args:
        git (GitRunner): The runner for the Git commands.
    """
    write_file(git, MY_FOLDER, SECRET_FILE, "A pinch of cardamom.\n")
    git.run(MY_FOLDER, "status", "--short")
    write_file(git, MY_FOLDER, ".gitignore", f"{SECRET_FILE}\n")
    git.run(MY_FOLDER, "status", "--short")
    git.run(MY_FOLDER, "check-ignore", "-v", SECRET_FILE)
    git.run(MY_FOLDER, "add", ".gitignore")
    git.run(MY_FOLDER, "commit", "-m", "Ignore the secret ingredient")


def use_branch(git):
    """
    Tries an idea on a branch, which is a separate line of work. The main branch does not change.

    Args:
        git (GitRunner): The runner for the Git commands.
    """
    git.run(MY_FOLDER, "switch", "-c", "add-toppings")
    write_file(git, MY_FOLDER, "toppings.txt", "Toppings\n- Honey\n- Banana\n")
    git.run(MY_FOLDER, "add", "toppings.txt")
    git.run(MY_FOLDER, "commit", "-m", "Add the toppings")
    git.run(MY_FOLDER, "switch", "main")
    git.run(MY_FOLDER, "branch")
    print("\nThe files tracked on main do not include toppings.txt.")
    git.run(MY_FOLDER, "ls-files")


def merge_branch(git):
    """
    Merges the branch into main. Main has no new commits of its own, so Git only moves it forward (fast-forward).

    Args:
        git (GitRunner): The runner for the Git commands.
    """
    git.run(MY_FOLDER, "merge", "add-toppings")
    git.run(MY_FOLDER, "branch", "-d", "add-toppings")
    git.run(MY_FOLDER, "log", "--oneline", "--graph", "--all")


def resolve_conflict(git):
    """
    Causes a merge conflict by changing the same line on two branches. Git cannot choose, so a person has to.

    Args:
        git (GitRunner): The runner for the Git commands.
    """
    recipe = RECIPE.replace("2 eggs", "3 eggs")
    git.run(MY_FOLDER, "switch", "-c", "vegan-recipe")
    write_file(git, MY_FOLDER, RECIPE_FILE, recipe.replace("300 ml milk", "300 ml oat milk"))
    git.run(MY_FOLDER, "commit", "--all", "-m", "Use oat milk")
    git.run(MY_FOLDER, "switch", "main")
    write_file(git, MY_FOLDER, RECIPE_FILE, recipe.replace("300 ml milk", "250 ml milk"))
    git.run(MY_FOLDER, "commit", "--all", "-m", "Use less milk")

    print("\nBoth branches changed the milk, so this merge stops with a conflict.")
    git.run(MY_FOLDER, "merge", "vegan-recipe", expected_exit_code=1)
    git.run(MY_FOLDER, "status", "--short")
    print(f"\n[{MY_FOLDER}] Git marked both versions in {RECIPE_FILE}:")
    print((git.workspace / MY_FOLDER / RECIPE_FILE).read_text(encoding="utf-8").rstrip())

    print("\nTo resolve it, keep the right text, remove the markers, and then add and commit the file.")
    write_file(git, MY_FOLDER, RECIPE_FILE, recipe.replace("300 ml milk", "250 ml oat milk"))
    git.run(MY_FOLDER, "add", RECIPE_FILE)
    git.run(MY_FOLDER, "commit", "-m", "Merge the vegan recipe")
    git.run(MY_FOLDER, "branch", "-d", "vegan-recipe")
    git.run(MY_FOLDER, "log", "--oneline", "--graph")


def push_to_remote(git):
    """
    Uploads the commits to a remote. A bare repository on this computer, with no working files, stands in for GitHub.

    Args:
        git (GitRunner): The runner for the Git commands.
    """
    (git.workspace / REMOTE_FOLDER).mkdir()
    git.run(REMOTE_FOLDER, "init", "--bare", "--initial-branch=main")
    git.run(MY_FOLDER, "remote", "add", "origin", f"../{REMOTE_FOLDER}")
    git.run(MY_FOLDER, "remote", "-v")
    git.run(MY_FOLDER, "push", "-u", "origin", "main")


def clone_repository(git):
    """
    Plays the part of a friend, who clones the remote repository, adds a commit and pushes it back.

    Args:
        git (GitRunner): The runner for the Git commands.
    """
    git.run(".", "clone", REMOTE_FOLDER, FRIEND_FOLDER)
    set_identity(git, FRIEND_FOLDER, name="Sample Friend", email="friend@example.com")
    write_file(git, FRIEND_FOLDER, "waffles.txt", "Waffles\n- 2 eggs\n- 250 g flour\n")
    git.run(FRIEND_FOLDER, "add", "waffles.txt")
    git.run(FRIEND_FOLDER, "commit", "-m", "Add the waffle recipe")
    git.run(FRIEND_FOLDER, "push")


def pull_changes(git):
    """
    Brings the friend's commit into the first repository. "pull" is a "fetch" followed by a "merge".

    Args:
        git (GitRunner): The runner for the Git commands.
    """
    git.run(MY_FOLDER, "fetch")
    git.run(MY_FOLDER, "status")
    git.run(MY_FOLDER, "pull")
    git.run(MY_FOLDER, "log", "--oneline", "--graph")


# Each step builds on the one before it.
DEMONSTRATION_STEPS = [
    ("Start a repository", start_repository),
    ("Make the first commit", make_first_commit),
    ("Compare versions", compare_versions),
    ("Restore a file", restore_file),
    ("Ignore a file", ignore_file),
    ("Work on a branch", use_branch),
    ("Merge the branch", merge_branch),
    ("Resolve a merge conflict", resolve_conflict),
    ("Push to a remote", push_to_remote),
    ("Clone the remote", clone_repository),
    ("Pull the changes", pull_changes)
]


def get_explanation(step):
    """
    Finds the explanation of a step, which is the first paragraph of its docstring.

    Args:
        step (Callable): The function of the step.

    Returns:
        str: The explanation.
    """
    return step.__doc__.strip().split("\n\n")[0]


def run_demonstration():
    """
    Runs every step with real Git commands in a new temporary folder, which is deleted at the end.
    """
    if shutil.which("git") is None:
        print("Git is not installed, or it is not on the PATH. Install it from https://git-scm.com and try again.")
        return
    with TemporaryDirectory(prefix="day70_git_") as temporary_folder:
        git = GitRunner(workspace=Path(temporary_folder).resolve())
        print("The commands run in a new temporary folder. Your repositories and Git settings are not used.")
        try:
            for number, (title, step) in enumerate(DEMONSTRATION_STEPS, start=1):
                input("\nPress Enter to continue.\n")
                print(f"Step {number} of {len(DEMONSTRATION_STEPS)}: {title}.")
                print(get_explanation(step))
                step(git)
        except subprocess.CalledProcessError as error:
            print(f"\nThis Git command stopped with exit code {error.returncode}. The demonstration needs Git 2.28 or "
                  f"later, so check yours with 'git --version'.")
            return
    print("\nThat is the end of the demonstration. The temporary folder has been deleted.")


def print_cheat_sheet():
    """
    Prints the Git commands grouped by task.
    """
    for task, commands in git_commands.items():
        print(f"\n{task}:")
        for command, explanation in commands:
            print(f"  {command:<36}{explanation}")


if __name__ == "__main__":
    does_user_wish_to_continue = True
    while does_user_wish_to_continue:
        user_choice = input("\nType 'demo' to watch Git at work, 'commands' for the cheat sheet or 'quit' to stop:\n")
        user_choice = user_choice.strip().lower()
        if user_choice == "demo":
            run_demonstration()
        elif user_choice == "commands":
            print_cheat_sheet()
        elif user_choice == "quit":
            does_user_wish_to_continue = False
            print("Goodbye!")
        else:
            print("Please type 'demo', 'commands' or 'quit'.")
