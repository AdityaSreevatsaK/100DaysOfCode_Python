import os
import stat
from pathlib import Path

from file_type_data import SHORTCUT_EXTENSIONS, UNFINISHED_DOWNLOAD_EXTENSIONS

# Constants
SYSTEM_FOLDER_NAMES = [
    "windows", "program files", "program files (x86)", "programdata", "$recycle.bin", "system volume information",
]
SYSTEM_FOLDER_VARIABLES = ["SystemRoot", "ProgramFiles", "ProgramFiles(x86)", "ProgramData"]
DEVICE_PATH_PREFIXES = ("\\\\?\\", "\\\\.\\")
HIDDEN_OR_SYSTEM = stat.FILE_ATTRIBUTE_HIDDEN | stat.FILE_ATTRIBUTE_SYSTEM


def is_link(path):
    """
    Checks whether a path is a symbolic link or a junction.

    Args:
        path (Path): Path to check.

    Returns:
        bool: True if the path leads somewhere else, False otherwise.
    """
    return path.is_symlink() or path.is_junction()


def is_system_folder(folder):
    """
    Checks whether a folder is, or is inside, a folder that belongs to Windows or to installed programs.

    Args:
        folder (Path): Resolved path of the folder.

    Returns:
        bool: True if the folder belongs to the system, False otherwise.
    """
    # The names also catch the system folders of another drive.
    if folder.parts[1].lower() in SYSTEM_FOLDER_NAMES:
        return True
    system_folders = [Path(os.environ[name]) for name in SYSTEM_FOLDER_VARIABLES if os.environ.get(name)]
    system_folders.append(Path.home() / "AppData")
    return any(folder.is_relative_to(system_folder) for system_folder in system_folders)


def is_inside_git_repository(folder):
    """
    Checks whether a folder is a Git repository or is anywhere inside one.

    Args:
        folder (Path): Resolved path of the folder.

    Returns:
        bool: True if the folder or one of its parents is a repository, False otherwise.
    """
    for place in [folder, *folder.parents]:
        # In a worktree or a submodule, .git is a file and not a folder.
        if os.path.lexists(place / ".git"):
            return True
        # A bare repository has no .git, only its contents.
        if (place / "HEAD").is_file() and (place / "objects").is_dir() and (place / "refs").is_dir():
            return True
    return False


def get_reason_to_refuse(folder):
    """
    Finds out why a folder must not be organised.

    Args:
        folder (Path): Path given by the user.

    Returns:
        str: Reason to refuse the folder, or None if it is safe to organise.
    """
    if not folder.is_absolute() or str(folder).startswith(DEVICE_PATH_PREFIXES):
        return "please give the full path, such as D:\\Holiday Photos"
    if is_link(folder):
        return "it is a link to another folder"
    if not folder.exists():
        return "it does not exist"
    if not folder.is_dir():
        return "it is not a folder"

    folder = folder.resolve()
    if folder == folder.parent:
        return "it is the root of a drive"
    if is_system_folder(folder):
        return "it belongs to Windows or to installed programs"
    if any(place.exists() and folder.samefile(place) for place in [Path.home(), *Path.home().parents]):
        return "it is your home folder, or contains it"
    if is_inside_git_repository(folder):
        return "it is inside a Git repository"
    if folder == Path(__file__).resolve().parent:
        return "it is the folder of this script"
    return None


def get_reason_to_leave_alone(path):
    """
    Finds out why an item in the folder must not be moved.

    Args:
        path (Path): Path of the item.

    Returns:
        str: Reason to leave the item alone, or None if it can be moved.
    """
    try:
        details = path.lstat()
    except OSError as error:
        return f"it cannot be read ({error.strerror})"

    if is_link(path):
        return "it is a link"
    if not stat.S_ISREG(details.st_mode):
        return "it is not a file"
    if details.st_file_attributes & HIDDEN_OR_SYSTEM or path.name.startswith((".", "~$")):
        return "it is a hidden or system file"
    if path.suffix.lower() in SHORTCUT_EXTENSIONS:
        return "it is a shortcut"
    if path.suffix.lower() in UNFINISHED_DOWNLOAD_EXTENSIONS:
        return "it is an unfinished download or a temporary file"
    # Windows ignores these endings, so another file could be moved by mistake.
    if path.name.endswith((".", " ")):
        return "its name ends with a dot or a space"
    return None


def get_reason_to_avoid_subfolder(subfolder):
    """
    Finds out why files must not be moved into, or out of, a subfolder.

    Args:
        subfolder (Path): Path of the subfolder, which may not exist yet.

    Returns:
        str: Reason to avoid the subfolder, or None if it can be used.
    """
    if is_link(subfolder):
        return f"{subfolder.name} is a link to another folder"
    if subfolder.exists() and not subfolder.is_dir():
        return f"a file is already named {subfolder.name}"
    if os.path.lexists(subfolder / ".git"):
        return f"{subfolder.name} is a Git repository"
    return None
