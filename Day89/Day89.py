import os
import secrets
from datetime import date

from dotenv import load_dotenv
from flask import Flask, abort, redirect, render_template, request, url_for
from flask_bootstrap import Bootstrap5
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CSRFProtect
from sqlalchemy import String, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from TaskForm import TaskForm

load_dotenv()

TASK_FILTERS = ("all", "active", "completed")
# The largest integer SQLite can store. Looking up a higher ID raises an OverflowError.
MAXIMUM_ID = 2 ** 63 - 1

print("Day 89 - 100 Days of Code.")
print("Welcome to To-Do List Website.")


class Base(DeclarativeBase):
    """
    Base class for the database models.
    """


app = Flask(__name__)
# Without a key in the environment, a new one is created on every run.
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///tasks.db"
app.config["BOOTSTRAP_SERVE_LOCAL"] = True
db = SQLAlchemy(app=app, model_class=Base)
Bootstrap5(app)
CSRFProtect(app)


class Task(db.Model):
    """
    A task in the to-do list.
    """
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    due_date: Mapped[date | None]
    is_completed: Mapped[bool] = mapped_column(default=False)


def get_chosen_filter():
    """
    Reads the filter chosen by the user from the URL.

    Returns:
        str: One of the task filters. It is "all" if the filter is missing or unknown.
    """
    chosen_filter = request.args.get("filter")
    return chosen_filter if chosen_filter in TASK_FILTERS else "all"


def redirect_to_tasks():
    """
    Redirects to the home page and keeps the chosen filter.

    Returns:
        Response: Redirect to the home page.
    """
    return redirect(url_for("home", filter=get_chosen_filter()))


def get_task_or_404(task_id):
    """
    Finds a task by its ID, and stops the request with a 404 error if it does not exist.

    Args:
        task_id (int): The ID of the task to find.

    Returns:
        Task: The task with that ID.
    """
    if task_id > MAXIMUM_ID:
        abort(404)
    return db.get_or_404(Task, task_id)


@app.route("/", methods=["GET", "POST"])
def home():
    """
    Renders the home page with the filtered tasks, and adds a new task once the form is valid.

    Returns:
        str | Response: Rendered HTML template for the home page, or a redirect to it.
    """
    form = TaskForm()
    if form.validate_on_submit():
        db.session.add(Task(title=form.title.data, due_date=form.due_date.data))
        db.session.commit()
        return redirect_to_tasks()

    chosen_filter = get_chosen_filter()
    # Active tasks come first, and the ones due earliest are at the top.
    task_query = db.select(Task).order_by(Task.is_completed, Task.due_date.nulls_last(), Task.id)
    if chosen_filter != "all":
        task_query = task_query.where(Task.is_completed == (chosen_filter == "completed"))

    return render_template(
        template_name_or_list="index.html",
        form=form,
        tasks=db.session.scalars(task_query).all(),
        remaining_count=db.session.scalar(db.select(func.count(Task.id)).where(~Task.is_completed)),
        task_filters=TASK_FILTERS,
        chosen_filter=chosen_filter,
        today=date.today(),
    )


@app.route("/toggle/<int:task_id>", methods=["POST"])
def toggle_task(task_id):
    """
    Marks an active task as done, and a completed task as not done.

    Args:
        task_id (int): The ID of the task to change.

    Returns:
        Response: Redirect to the home page.
    """
    task = get_task_or_404(task_id=task_id)
    task.is_completed = not task.is_completed
    db.session.commit()
    return redirect_to_tasks()


@app.route("/edit/<int:task_id>", methods=["GET", "POST"])
def edit_task(task_id):
    """
    Renders the form to edit a task, and saves the changes once the form is valid.

    Args:
        task_id (int): The ID of the task to edit.

    Returns:
        str | Response: Rendered HTML template for the form, or a redirect to the home page.
    """
    task = get_task_or_404(task_id=task_id)
    form = TaskForm(obj=task)
    if form.validate_on_submit():
        task.title = form.title.data
        task.due_date = form.due_date.data
        db.session.commit()
        return redirect_to_tasks()
    return render_template(template_name_or_list="edit.html", form=form, chosen_filter=get_chosen_filter())


@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    """
    Deletes a task.

    Args:
        task_id (int): The ID of the task to delete.

    Returns:
        Response: Redirect to the home page.
    """
    db.session.delete(get_task_or_404(task_id=task_id))
    db.session.commit()
    return redirect_to_tasks()


with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(port=5000)
