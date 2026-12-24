import base64
from io import BytesIO

import numpy as np
from flask import Flask, render_template, request
from PIL import Image, ImageOps, UnidentifiedImageError

NUMBER_OF_COLOURS = 10
MAXIMUM_UPLOAD_MEGABYTES = 10
MAXIMUM_PIXELS = 40_000_000
ALLOWED_FORMATS = ("PNG", "JPEG", "WEBP", "GIF", "BMP")
SAMPLE_SIZE = (400, 400)
PREVIEW_SIZE = (600, 600)
MINIMUM_ALPHA = 128  # Pixels more transparent than this are ignored.
SHADE_STEP = 8  # Shades within the same step of 8 are counted together.
SIMILAR_COLOUR_DISTANCE = 40  # Colours closer than this in RGB space belong to the same group.

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAXIMUM_UPLOAD_MEGABYTES * 1024 * 1024

print("Day 92 - 100 Days of Code.")
print("Welcome to Image Colour Palette Generator.")


def open_image(uploaded_file):
    """
    Opens an uploaded file in memory and checks that it is an image of a reasonable size.

    Args:
        uploaded_file (FileStorage): The file sent by the user.

    Returns:
        Image: The image with an alpha channel, turned the right way up.

    Raises:
        ValueError: If the file is not a supported image or has too many pixels.
    """
    try:
        image = Image.open(uploaded_file.stream, formats=ALLOWED_FORMATS)
        # The size is read from the file header, so a huge image is refused before it is decoded.
        if image.width * image.height > MAXIMUM_PIXELS:
            raise ValueError(f"The image is too large. The limit is {MAXIMUM_PIXELS // 1_000_000} megapixels.")
        return ImageOps.exif_transpose(image).convert("RGBA")
    except Image.DecompressionBombError as error:
        raise ValueError("The image is too large.") from error
    except (UnidentifiedImageError, OSError, SyntaxError) as error:
        raise ValueError("That file could not be read. Please upload a PNG, JPEG, WebP, GIF or BMP image.") from error


def get_common_colours(image):
    """
    Finds the most common colours of an image, with near-identical shades grouped together.

    Args:
        image (Image): The image with an alpha channel.

    Returns:
        list[dict]: The hex code and percentage of each colour, from the most to the least common.

    Raises:
        ValueError: If every pixel of the image is transparent.
    """
    sample = image.copy()
    sample.thumbnail(SAMPLE_SIZE, Image.Resampling.NEAREST)  # Nearest keeps the original colours unblended.
    pixels = np.asarray(sample).reshape(-1, 4)
    pixels = pixels[pixels[:, 3] >= MINIMUM_ALPHA][:, :3]
    if len(pixels) == 0:
        raise ValueError("The image is completely transparent, so it has no colours to show.")

    # Count similar shades together and take the average colour of each shade.
    _, shade_numbers, shade_counts = np.unique(pixels // SHADE_STEP, axis=0, return_inverse=True, return_counts=True)
    shade_numbers = shade_numbers.reshape(-1)
    shades = np.column_stack([np.bincount(shade_numbers, weights=pixels[:, channel]) for channel in range(3)])
    shades /= shade_counts[:, np.newaxis]

    # Take the most common shade left, group every shade close to it, and repeat until none are left.
    colour_groups = []
    while len(shades) > 0:
        main_shade = shades[shade_counts.argmax()]
        is_similar = np.linalg.norm(shades - main_shade, axis=1) < SIMILAR_COLOUR_DISTANCE
        colour_groups.append((int(shade_counts[is_similar].sum()), main_shade))
        shades, shade_counts = shades[~is_similar], shade_counts[~is_similar]

    colour_groups.sort(key=lambda group: group[0], reverse=True)
    return [{
        "hex_code": "#{:02X}{:02X}{:02X}".format(*(round(channel) for channel in main_shade)),
        "percentage": 100 * count / len(pixels)
    } for count, main_shade in colour_groups[:NUMBER_OF_COLOURS]]


def get_preview(image):
    """
    Creates a small preview of the image that can be placed directly in the page.

    Args:
        image (Image): The image with an alpha channel.

    Returns:
        str: The preview as a PNG data URL, so that nothing is saved on disk.
    """
    preview = image.copy()
    preview.thumbnail(PREVIEW_SIZE)
    buffer = BytesIO()
    preview.save(buffer, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode()


def render_error(error_message, status_code):
    """
    Renders the home page with an error message.

    Args:
        error_message (str): The message to show to the user.
        status_code (int): The HTTP status code of the response.

    Returns:
        tuple: Rendered HTML template for the home page and the status code.
    """
    return render_template(template_name_or_list="index.html", error_message=error_message), status_code


@app.route("/")
def home():
    """
    Renders the home page with the upload form.

    Returns:
        str: Rendered HTML template for the home page.
    """
    return render_template(template_name_or_list="index.html")


@app.route("/", methods=["POST"])
def show_palette():
    """
    Renders the colour palette of the uploaded image.

    Returns:
        str: Rendered HTML template for the home page with the preview and the most common colours.
    """
    uploaded_file = request.files.get("image")
    if uploaded_file is None or uploaded_file.filename == "":
        return render_error("Please choose an image first.", status_code=400)
    try:
        image = open_image(uploaded_file)
        colours = get_common_colours(image)
    except ValueError as error:
        return render_error(str(error), status_code=400)
    return render_template(template_name_or_list="index.html", colours=colours, preview=get_preview(image))


@app.errorhandler(413)
def upload_too_large(_error):
    """
    Renders the home page when the uploaded file is over the size limit.

    Returns:
        tuple: Rendered HTML template for the home page and the status code.
    """
    return render_error(f"The file is too large. The limit is {MAXIMUM_UPLOAD_MEGABYTES} MB.", status_code=413)


if __name__ == "__main__":
    app.run(port=5000)
