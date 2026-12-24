from flask_wtf import FlaskForm
from wtforms import DateField, StringField, SubmitField
from wtforms.validators import DataRequired, Length, Optional


class TaskForm(FlaskForm):
    """
    Form to add or edit a task.
    """
    title = StringField(label="Task", filters=[lambda title: title.strip() if title else title],
                        validators=[DataRequired(message="Enter a task."), Length(max=200)])
    due_date = DateField(label="Due date (optional)", validators=[Optional()])
    submit = SubmitField(label="Save")
