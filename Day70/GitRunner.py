import os
import subprocess


class GitRunner:
    """
    Runs real Git commands inside a workspace folder, cut off from every other repository and from the user's settings.
    """

    def __init__(self, workspace):
        self.workspace = workspace
        self.environment = self.get_isolated_environment()

    def get_isolated_environment(self):
        """
        Method to copy the environment variables without the ones that could point Git to another repository.
        """
        environment = {name: value for name, value in os.environ.items() if not name.upper().startswith("GIT_")}
        environment.update({
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
            # Versions before Git 2.32 do not know GIT_CONFIG_GLOBAL and look for the settings in these folders.
            "HOME": str(self.workspace),
            "XDG_CONFIG_HOME": str(self.workspace),
            # Git never searches the folders above the workspace for a repository.
            "GIT_CEILING_DIRECTORIES": str(self.workspace),
            "GIT_TERMINAL_PROMPT": "0"
        })
        return environment

    def run(self, folder, *arguments, expected_exit_code=0):
        """
        Method to run a Git command in a folder of the workspace, and print the command along with its output.
        """
        print(f"\n[{folder}] $ {subprocess.list2cmdline(['git', *arguments])}")
        result = subprocess.run(
            args=["git", *arguments],
            cwd=self.workspace / folder,
            env=self.environment,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            encoding="utf-8",
            errors="replace"
        )
        if result.stdout:
            # The full path is long and contains the name of the user.
            print(result.stdout.replace(self.workspace.as_posix(), "<workspace>").rstrip())
        if result.returncode != expected_exit_code:
            raise subprocess.CalledProcessError(result.returncode, result.args)
