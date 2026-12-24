from flask_ckeditor import CKEditorField
from flask_wtf import FlaskForm
from wtforms import SubmitField
from wtforms.validators import DataRequired

from HtmlSanitiser import sanitise_html


class CommentForm(FlaskForm):
    """
    Form used to comment on a blog post.
    """
    # The filter cleans the comment before it is validated or stored.
    comment_text = CKEditorField(label="Comment", validators=[DataRequired()], filters=[sanitise_html])
    submit = SubmitField(label="Submit Comment")
