from collections import Counter

from flask import Flask, abort, render_template

from portfolio_data import CATEGORIES, GITHUB_PROFILE_URL, PROJECTS, REPOSITORY_URL

NUMBER_OF_DAYS = 100
FEATURED_DAYS = (80, 87, 92)  # Each of these days has a drawing in templates/drawings.
NUMBER_OF_MAIN_TOOLS = 9

print("Day 83 - 100 Days of Code.")
print("Welcome to Portfolio Website.")

app = Flask(__name__)


def get_projects_in_category(category):
    """
    Finds the projects of one category.

    Args:
        category (str): The key of the category, as used in CATEGORIES.

    Returns:
        list[dict]: The projects of the category, in the order of their days.
    """
    return [project for project in PROJECTS if project["category"] == category]


@app.template_global()
def get_project_url(project):
    """
    Builds the address of the GitHub folder of a project.

    Args:
        project (dict): The project to link to.

    Returns:
        str: URL of the folder in the repository of the challenge.
    """
    return f"{REPOSITORY_URL}/tree/master/Day{project['day']}"


@app.context_processor
def add_shared_values():
    """
    Makes the values needed on several pages available to every template.

    Returns:
        dict: The GitHub links, the categories and the number of projects in each category.
    """
    return {
        "github_profile_url": GITHUB_PROFILE_URL,
        "repository_url": REPOSITORY_URL,
        "categories": CATEGORIES,
        "category_counts": Counter(project["category"] for project in PROJECTS),
        "number_of_projects": len(PROJECTS),
    }


@app.route("/")
def home():
    """
    Renders the home page with the map of the 100 days and the featured projects.

    Returns:
        str: Rendered HTML template for the home page.
    """
    projects_by_day = {project["day"]: project for project in PROJECTS}
    return render_template(
        template_name_or_list="index.html",
        number_of_days=NUMBER_OF_DAYS,
        projects_by_day=projects_by_day,
        featured_projects=[projects_by_day[day] for day in FEATURED_DAYS],
    )


@app.route("/projects")
def show_all_projects():
    """
    Renders the projects page with every project.

    Returns:
        str: Rendered HTML template for the projects page.
    """
    return render_template(template_name_or_list="projects.html", projects=PROJECTS, chosen_category=None)


@app.route("/projects/<category>")
def show_category(category):
    """
    Renders the projects page with the projects of one category.

    Args:
        category (str): The key of the category chosen by the visitor.

    Returns:
        str: Rendered HTML template for the projects page, or a 404 error if the category does not exist.
    """
    if category not in CATEGORIES:
        abort(404)
    return render_template(
        template_name_or_list="projects.html",
        projects=get_projects_in_category(category=category),
        chosen_category=category,
    )


@app.route("/about")
def about():
    """
    Renders the "About" page with the tools used most often.

    Returns:
        str: Rendered HTML template for the "About" page.
    """
    tool_counts = Counter(tool for project in PROJECTS for tool in project["tools"])
    return render_template(
        template_name_or_list="about.html",
        main_tools=tool_counts.most_common(NUMBER_OF_MAIN_TOOLS),
    )


@app.errorhandler(404)
def page_not_found(_error):
    """
    Renders a helpful page when an address does not exist.

    Returns:
        tuple[str, int]: Rendered HTML template for the error page and the status code 404.
    """
    return render_template(template_name_or_list="404.html"), 404


if __name__ == "__main__":
    app.run(port=5000)
