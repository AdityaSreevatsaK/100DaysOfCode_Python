from flask_ckeditor import CKEditorField
from flask_wtf import FlaskForm
from wtforms import EmailField, PasswordField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, Length, Regexp

from HtmlSanitiser import sanitise_html


class RegisterForm(FlaskForm):
    """Form used to register a new user."""
    name = StringField(label="Name", validators=[DataRequired(), Length(max=100)])
    email = EmailField(label="Email", validators=[DataRequired(), Email(), Length(max=250)])
    password = PasswordField(label="Password", validators=[DataRequired(), Length(min=8)])
    submit = SubmitField(label="Sign Me Up")


class LoginForm(FlaskForm):
    """Form used to log in."""
    email = EmailField(label="Email", validators=[DataRequired()])
    password = PasswordField(label="Password", validators=[DataRequired()])
    submit = SubmitField(label="Let Me In")


class CreatePostForm(FlaskForm):
    """Form used to create and edit a blog post."""
    title = StringField(label="Blog Post Title", validators=[DataRequired(), Length(max=250)])
    subtitle = StringField(label="Subtitle", validators=[DataRequired(), Length(max=250)])
    # Quotes and brackets are refused, because the address is placed inside the page's CSS.
    img_url = StringField(label="Blog Image URL", validators=[
        DataRequired(),
        Length(max=500),
        Regexp(r"^(https?://|/static/)[^\s'\"()\\<>]+$",
               message="Enter an image address that starts with https:// or /static/.")
    ])
    # The filter cleans the body before it is validated, stored or shown in the editor.
    body = CKEditorField(label="Blog Content", validators=[DataRequired()], filters=[sanitise_html])
    submit = SubmitField(label="Submit Post")


class CommentForm(FlaskForm):
    """Form used to comment on a blog post."""
    # The filter cleans the comment before it is validated or stored.
    comment_text = CKEditorField(label="Comment", validators=[DataRequired()], filters=[sanitise_html])
    submit = SubmitField(label="Submit Comment")
