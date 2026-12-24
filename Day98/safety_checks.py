import os
import stat
from pathlib import Path

from file_type_data import SHORTCUT_EXTENSIONS, UNFINISHED_DOWNLOAD_EXTENSIONS

SYSTEM_FOLDER_NAMES = ["windows", "program files", "program files (x86)", "programdata", "$recycle.bin",
                       "system volume information"]


def is_link(path):
    """Checks whether a path is a symbolic link or a junction, which lead somewhere else."""
    return path.is_symlink() or path.is_junction()


def get_reason_to_refuse(folder):
    """Returns the reason why a folder must not be organised, or None if it is safe."""
    if os.name != "nt":
        return "this script relies on how Windows moves files, so it only runs on Windows"
    if not folder.is_absolute() or str(folder).startswith(("\\\\?\\", "\\\\.\\")):
        return "please give the full path, such as D:\\Holiday Photos"
    if is_link(folder):
        return "it is a link to another folder"
    if not folder.is_dir():
        return "it does not exist, or it is not a folder"

    # The real path has no '..' or links in it, so a protected folder cannot be reached in another way.
    folder = folder.resolve()
    if folder == folder.parent:
        return "it is the root of a drive"

    # The names also catch the system folders of another drive.
    system_folders = [Path.home() / "AppData"]
    for variable in ["SystemRoot", "ProgramFiles", "ProgramFiles(x86)", "ProgramData"]:
        if os.environ.get(variable):
            system_folders.append(Path(os.environ[variable]))
    if folder.parts[1].lower() in SYSTEM_FOLDER_NAMES or any(folder.is_relative_to(place) for place in system_folders):
        return "it belongs to Windows or to installed programs"

    for place in [Path.home(), *Path.home().parents]:
        if place.exists() and folder.samefile(place):
            return "it is your home folder, or contains it"

    for place in [folder, *folder.parents]:
        # A bare repository has no .git, only its contents.
        is_bare_repository = (place / "HEAD").is_file() and (place / "objects").is_dir() and (place / "refs").is_dir()
        if os.path.lexists(place / ".git") or is_bare_repository:
            return "it is inside a Git repository"
    if folder == Path(__file__).resolve().parent:
        return "it is the folder of this script"
    return None


def get_reason_to_leave_alone(path):
    """Returns the reason why a file must not be moved, or None if it can be moved."""
    try:
        details = path.lstat()
    except OSError as error:
        return f"it cannot be read ({error.strerror})"

    if is_link(path):
        return "it is a link"
    if not stat.S_ISREG(details.st_mode):
        return "it is not a file"
    is_hidden = details.st_file_attributes & (stat.FILE_ATTRIBUTE_HIDDEN | stat.FILE_ATTRIBUTE_SYSTEM)
    if is_hidden or path.name.startswith((".", "~$")):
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
    """Returns the reason why files must not be moved into or out of a subfolder, or None if it can be used."""
    if is_link(subfolder):
        return f"{subfolder.name} is a link to another folder"
    if subfolder.exists() and not subfolder.is_dir():
        return f"a file is already named {subfolder.name}"
    if os.path.lexists(subfolder / ".git"):
        return f"{subfolder.name} is a Git repository"
    return None
