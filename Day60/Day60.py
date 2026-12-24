import os
import smtplib
import ssl
from email.message import EmailMessage

import requests
from dotenv import load_dotenv
from email_validator import EmailNotValidError, validate_email
from flask import Flask, abort, render_template, request

# Set EMAIL_ADDRESS, EMAIL_PASSWORD and SMTP_ADDRESS (e.g. smtp.gmail.com) as environment variables or in a .env file.
load_dotenv()
my_email = os.environ.get("EMAIL_ADDRESS")
my_password = os.environ.get("EMAIL_PASSWORD")
smtp_address = os.environ.get("SMTP_ADDRESS")

print("Day 60 - 100 Days of Code.")
print("Welcome to Blog Website with a Contact Form.")

posts = requests.get(url="https://api.npoint.io/c790b4d5cab58020d391", timeout=10).json()

app = Flask(__name__)


def is_email_valid(email):
    """Checks whether the text is a complete email address, without contacting the internet."""
    try:
        validate_email(email, check_deliverability=False)
    except EmailNotValidError:
        return False
    # Addresses with other characters do not work with every mail server.
    return email.isascii()


def send_email(name, email, phone, message):
    """Emails the details entered in the contact form to the owner of the blog."""
    email_message = EmailMessage()
    # Joining the words again removes line breaks, so that a name cannot add headers of its own.
    email_message["Subject"] = f"New blog message from {' '.join(name.split())}"
    email_message["From"] = my_email
    email_message["To"] = my_email
    email_message["Reply-To"] = email
    email_message.set_content(f"Name: {name}\nEmail: {email}\nPhone: {phone}\nMessage: {message}")

    # For Gmail SMTP, the port value of 587 indicates STARTTLS (encryption upgrade).
    with smtplib.SMTP(smtp_address, port=587, timeout=10) as connection:
        connection.starttls(context=ssl.create_default_context())
        connection.login(user=my_email, password=my_password)
        connection.send_message(email_message)


@app.route('/')
def get_all_posts():
    """Renders the homepage with all the blog posts."""
    return render_template(template_name_or_list="index.html", all_posts=posts)


@app.route("/about")
def about():
    """Renders the "About" page."""
    return render_template(template_name_or_list="about.html")


@app.route("/contact", methods=["GET", "POST"])
def contact():
    """Renders the "Contact" page and emails the message when the form is submitted."""
    if request.method == "GET":
        return render_template(template_name_or_list="contact.html", heading="Contact Me", form_data={})

    form_data = {}
    for field in ["name", "email", "phone", "message"]:
        form_data[field] = request.form.get(field, "").strip()

    if "" in form_data.values():
        error, status_code = "Please fill in every field.", 400
    elif not is_email_valid(form_data["email"]):
        error, status_code = "Please enter a valid email address.", 400
    elif not (my_email and my_password and smtp_address):
        error, status_code = "Your message was not sent, because email is not set up on this website yet.", 503
    else:
        try:
            send_email(**form_data)
            return render_template(template_name_or_list="contact.html", heading="Successfully sent your message.",
                                   form_data={})
        except (smtplib.SMTPException, OSError, ValueError) as mail_error:
            app.logger.error("The contact email could not be sent. %s", mail_error)
            error, status_code = "Your message could not be sent. Please try again later.", 502

    # The visitor's text is passed back, so that nothing has to be typed again.
    return render_template(template_name_or_list="contact.html", heading="Contact Me", form_data=form_data,
                           error=error), status_code


@app.route("/post/<int:index>")
def show_post(index):
    """Renders a specific blog post based on its ID, or a 404 error when it does not exist."""
    for blog_post in posts:
        if blog_post["id"] == index:
            return render_template(template_name_or_list="post.html", post=blog_post)
    abort(404)


if __name__ == "__main__":
    app.run(port=5000)
