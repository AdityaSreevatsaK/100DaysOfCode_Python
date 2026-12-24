from collections import Counter

from flask import Flask, abort, render_template

from portfolio_data import CATEGORIES, GITHUB_PROFILE_URL, PROJECTS, REPOSITORY_URL

print("Day 83 - 100 Days of Code.")
print("Welcome to Portfolio Website.")

app = Flask(__name__)


@app.context_processor
def add_shared_values():
    """Makes the values needed on several pages available to every template."""
    return {
        "github_profile_url": GITHUB_PROFILE_URL,
        "repository_url": REPOSITORY_URL,
        "categories": CATEGORIES,
        "category_counts": Counter(project["category"] for project in PROJECTS),
        "number_of_projects": len(PROJECTS),
    }


@app.route("/")
def home():
    """Renders the home page with the map of the 100 days and the featured projects."""
    projects_by_day = {project["day"]: project for project in PROJECTS}
    # Each featured project has a drawing in templates/drawings.
    featured_projects = [projects_by_day[80], projects_by_day[87], projects_by_day[92]]
    return render_template(template_name_or_list="index.html", number_of_days=100, projects_by_day=projects_by_day,
                           featured_projects=featured_projects)


@app.route("/projects")
def show_all_projects():
    """Renders the projects page with every project."""
    return render_template(template_name_or_list="projects.html", projects=PROJECTS, chosen_category=None)


@app.route("/projects/<category>")
def show_category(category):
    """Renders the projects page with the projects of one category."""
    if category not in CATEGORIES:
        abort(404)
    projects = [project for project in PROJECTS if project["category"] == category]
    return render_template(template_name_or_list="projects.html", projects=projects, chosen_category=category)


@app.route("/about")
def about():
    """Renders the "About" page with the nine tools used most often."""
    tool_counts = Counter()
    for project in PROJECTS:
        tool_counts.update(project["tools"])
    return render_template(template_name_or_list="about.html", main_tools=tool_counts.most_common(9))


@app.errorhandler(404)
def page_not_found(_error):
    """Renders a helpful page when an address does not exist."""
    return render_template(template_name_or_list="404.html"), 404


if __name__ == "__main__":
    app.run(port=5000)
