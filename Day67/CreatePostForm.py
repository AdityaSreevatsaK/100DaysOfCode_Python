from flask_ckeditor import CKEditorField
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired, Length, Regexp

from HtmlSanitiser import sanitise_html

# Quotes and brackets are refused, because the address is placed inside the page's CSS.
IMAGE_URL_PATTERN = r"^(https?://|/static/)[^\s'\"()\\<>]+$"


class CreatePostForm(FlaskForm):
    """
    Form used to create and edit a blog post.
    """
    title = StringField(label="Blog Post Title", validators=[DataRequired(), Length(max=250)])
    subtitle = StringField(label="Subtitle", validators=[DataRequired(), Length(max=250)])
    author = StringField(label="Your Name", validators=[DataRequired(), Length(max=100)])
    img_url = StringField(
        label="Blog Image URL",
        validators=[
            DataRequired(),
            Length(max=500),
            Regexp(IMAGE_URL_PATTERN, message="Enter an image address that starts with https:// or /static/.")
        ]
    )
    # The filter cleans the body before it is validated, stored or shown in the editor.
    body = CKEditorField(label="Blog Content", validators=[DataRequired()], filters=[sanitise_html])
    submit = SubmitField(label="Submit Post")
