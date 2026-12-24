import base64
from io import BytesIO

import numpy as np
from flask import Flask, render_template, request
from PIL import Image, ImageOps

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB

print("Day 92 - 100 Days of Code.")
print("Welcome to Image Colour Palette Generator.")


def open_image(uploaded_file):
    """Opens an uploaded file in memory. Raises a ValueError if it is not an image or is too large."""
    try:
        image = Image.open(uploaded_file.stream, formats=["PNG", "JPEG", "WEBP", "GIF", "BMP"])
        # The size is read from the file header, so a huge image is refused before it is decoded.
        if image.width * image.height > 40_000_000:
            raise ValueError("The image is too large. The limit is 40 megapixels.")
        return ImageOps.exif_transpose(image).convert("RGBA")
    except Image.DecompressionBombError:
        raise ValueError("The image is too large.")
    except (OSError, SyntaxError):  # Pillow raises a SyntaxError for some damaged PNG files.
        raise ValueError("That file could not be read. Please upload a PNG, JPEG, WebP, GIF or BMP image.")


def get_common_colours(image):
    """Finds the ten most common colours of an image, with near-identical shades grouped together."""
    sample = image.copy()
    sample.thumbnail((400, 400), Image.Resampling.NEAREST)  # Nearest keeps the original colours unblended.
    pixels = np.asarray(sample).reshape(-1, 4)
    pixels = pixels[pixels[:, 3] >= 128][:, :3]  # Leave out the pixels that are mostly transparent.
    if len(pixels) == 0:
        raise ValueError("The image is completely transparent, so it has no colours to show.")

    # Round shades down to steps of 8 to count similar ones together, and take the average colour of each.
    _, shade_numbers, shade_counts = np.unique(pixels // 8, axis=0, return_inverse=True, return_counts=True)
    shade_numbers = shade_numbers.reshape(-1)
    shades = np.column_stack([np.bincount(shade_numbers, weights=pixels[:, channel]) for channel in range(3)])
    shades /= shade_counts[:, np.newaxis]

    # Take the most common shade left, group every shade close to it, and repeat until none are left.
    colour_groups = []
    while len(shades) > 0:
        main_shade = shades[shade_counts.argmax()]
        is_similar = np.linalg.norm(shades - main_shade, axis=1) < 40
        colour_groups.append((int(shade_counts[is_similar].sum()), main_shade))
        shades, shade_counts = shades[~is_similar], shade_counts[~is_similar]
    colour_groups.sort(key=lambda group: group[0], reverse=True)

    colours = []
    for count, (red, green, blue) in colour_groups[:10]:
        colours.append({
            "hex_code": f"#{round(red):02X}{round(green):02X}{round(blue):02X}",
            "percentage": 100 * count / len(pixels),
        })
    return colours


def get_preview(image):
    """Creates a small preview that is placed directly in the page, so that nothing is saved on disk."""
    preview = image.copy()
    preview.thumbnail((600, 600))
    buffer = BytesIO()
    preview.save(buffer, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode()


def render_error(error_message, status_code):
    """Renders the home page with an error message."""
    return render_template(template_name_or_list="index.html", error_message=error_message), status_code


@app.route("/")
def home():
    """Renders the home page with the upload form."""
    return render_template(template_name_or_list="index.html")


@app.route("/", methods=["POST"])
def show_palette():
    """Renders the home page with a preview of the uploaded image and its most common colours."""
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
    """Renders the home page when the uploaded file is over the size limit."""
    return render_error("The file is too large. The limit is 10 MB.", status_code=413)


if __name__ == "__main__":
    app.run(port=5000)
