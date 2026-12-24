# Cheat sheet of the Git commands, grouped by the task they help with. Each entry is a command and its explanation.
git_commands = {
    "Starting a repository": [
        ("git init", "Turns the current folder into a Git repository."),
        ("git config user.name \"<name>\"", "Sets the name shown on the commits of this repository."),
        ("git config user.email \"<email>\"", "Sets the email shown on the commits of this repository."),
        ("git clone <url>", "Copies a remote repository, along with its history, into a new folder.")
    ],
    "Saving changes": [
        ("git status", "Shows which files are new, changed or ready to be committed."),
        ("git add <file>", "Moves a file to the staging area, ready for the next commit."),
        ("git add .", "Stages every change in the current folder. Check the status first."),
        ("git commit -m \"<message>\"", "Saves the staged changes as a new point in the history.")
    ],
    "Looking at the history": [
        ("git log", "Lists the commits, newest first."),
        ("git log --oneline --graph --all", "Draws the commits of every branch, one line each."),
        ("git diff", "Shows the changes that are not staged yet."),
        ("git diff --staged", "Shows the changes that the next commit will contain.")
    ],
    "Undoing changes": [
        ("git restore <file>", "Throws away the unstaged changes to a file. They cannot be recovered."),
        ("git restore --staged <file>", "Takes a file out of the staging area and keeps its changes."),
        ("git revert <commit>", "Adds a new commit that undoes an earlier one. Safe for shared branches.")
    ],
    "Ignoring files": [
        (".gitignore", "A file, not a command. It lists the files that Git should not track, such as .env."),
        ("git check-ignore -v <file>", "Shows which rule ignores a file."),
        ("git rm --cached <file>", "Stops tracking a file but keeps it on the disk.")
    ],
    "Branching and merging": [
        ("git branch", "Lists the branches and marks the current one with a star."),
        ("git switch -c <branch>", "Creates a branch and moves to it."),
        ("git switch <branch>", "Moves to an existing branch."),
        ("git merge <branch>", "Brings the commits of another branch into the current one."),
        ("git merge --abort", "Cancels a merge that has conflicts."),
        ("git branch -d <branch>", "Deletes a branch that has already been merged.")
    ],
    "Working with a remote": [
        ("git remote add origin <url>", "Connects the repository to a remote one and names it origin."),
        ("git remote -v", "Lists the remote repositories."),
        ("git push -u origin main", "Uploads the branch, and remembers where to push it next time."),
        ("git fetch", "Downloads new commits without changing any files."),
        ("git pull", "Downloads new commits and merges them into the current branch.")
    ]
}
