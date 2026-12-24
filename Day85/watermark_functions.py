from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

FONT_FILE = "pala.ttf"
REFERENCE_FONT_SIZE = 100
TEXT_COLOUR = "white"
OUTLINE_COLOUR = "black"
MARGIN_PERCENTAGE = 2
SAVE_QUALITY = 95
POSITIONS = ("Top Left", "Top Right", "Centre", "Bottom Left", "Bottom Right")
SAVE_FORMATS = {".png": "PNG", ".jpg": "JPEG", ".jpeg": "JPEG", ".webp": "WEBP", ".bmp": "BMP"}
FORMATS_WITHOUT_TRANSPARENCY = ("JPEG", "BMP")


def load_image(file_path):
    """
    Opens an image, turned the right way up and with a transparency channel.

    Args:
        file_path (str | Path): The image to open.

    Returns:
        Image.Image: The image in RGBA mode.

    Raises:
        ValueError: If the file is not an image that can be read.
    """
    try:
        with Image.open(file_path) as opened_image:
            # Photos from phones are often stored sideways, along with a note on how to rotate them.
            image = ImageOps.exif_transpose(opened_image)
            if image.mode.startswith("I"):
                # Bring 16-bit greyscale values down to 8 bits. Otherwise, almost everything turns white.
                image = image.convert("I").point(lambda value: value / 256).convert("L")
            colour_profile = image.info.get("icc_profile") if image.mode in ("RGB", "RGBA", "P") else None
            image = image.convert("RGBA")
    except (OSError, SyntaxError, ValueError, Image.DecompressionBombError) as error:
        raise ValueError(f"'{Path(file_path).name}' could not be read as an image.") from error
    image.info = {"icc_profile": colour_profile}
    return image


def load_font(font_size):
    """
    Loads the watermark font, or Pillow's own font on computers that do not have it.

    Args:
        font_size (int): The size of the font.

    Returns:
        ImageFont.FreeTypeFont: The font in the requested size.
    """
    try:
        return ImageFont.truetype(FONT_FILE, font_size)
    except OSError:
        return ImageFont.load_default(font_size)


def calculate_fitting_scale(size, maximum_size):
    """
    Calculates how much to scale a size, so that it fills the maximum size without exceeding it.

    Args:
        size (tuple[int, int]): The current width and height.
        maximum_size (tuple[int, int]): The largest width and height allowed.

    Returns:
        float: The scale for both the width and the height.
    """
    return min(maximum_size[0] / max(size[0], 1), maximum_size[1] / max(size[1], 1))


def create_text_watermark(text, maximum_size):
    """
    Draws outlined text on a transparent background, so that it is readable on light and dark images.

    Args:
        text (str): The text of the watermark.
        maximum_size (tuple[int, int]): The largest width and height allowed.

    Returns:
        Image.Image: The watermark in RGBA mode.
    """
    left, top, right, bottom = load_font(REFERENCE_FONT_SIZE).getbbox(text)
    scale = calculate_fitting_scale((right - left, bottom - top), maximum_size)
    font_size = max(1, int(REFERENCE_FONT_SIZE * scale))
    font = load_font(font_size)
    outline_width = max(1, font_size // 40)
    left, top, right, bottom = (int(edge) for edge in font.getbbox(text, stroke_width=outline_width))
    watermark = Image.new("RGBA", (max(1, right - left), max(1, bottom - top)))
    ImageDraw.Draw(watermark).text((-left, -top), text, font=font, fill=TEXT_COLOUR,
                                   stroke_width=outline_width, stroke_fill=OUTLINE_COLOUR)
    # The outline can push the text slightly over the limit.
    watermark.thumbnail(maximum_size)
    return watermark


def resize_logo(logo, maximum_size):
    """
    Resizes a logo to fit the maximum size, keeping its proportions.

    Args:
        logo (Image.Image): The logo in RGBA mode.
        maximum_size (tuple[int, int]): The largest width and height allowed.

    Returns:
        Image.Image: The resized logo.
    """
    scale = calculate_fitting_scale(logo.size, maximum_size)
    return logo.resize((max(1, int(logo.width * scale)), max(1, int(logo.height * scale))))


def calculate_watermark_position(image_size, watermark_size, position):
    """
    Calculates where the top left corner of the watermark goes, leaving a small margin at the edges.

    Args:
        image_size (tuple[int, int]): The width and height of the image.
        watermark_size (tuple[int, int]): The width and height of the watermark.
        position (str): One of the POSITIONS.

    Returns:
        tuple[int, int]: The x and y coordinates.
    """
    free_width = image_size[0] - watermark_size[0]
    free_height = image_size[1] - watermark_size[1]
    if position == "Centre":
        return free_width // 2, free_height // 2
    margin = min(image_size) * MARGIN_PERCENTAGE // 100
    # A very large watermark leaves less space than the margin.
    x_position = max(free_width - margin, 0) if "Right" in position else min(margin, free_width)
    y_position = max(free_height - margin, 0) if "Bottom" in position else min(margin, free_height)
    return x_position, y_position


def apply_watermark(image, watermark_source, position, opacity, size):
    """
    Adds a watermark to a copy of the image. Sizes are relative, so a small preview looks like the final image.

    Args:
        image (Image.Image): The image in RGBA mode. It is not changed.
        watermark_source (str | Image.Image): The text, or the logo in RGBA mode.
        position (str): One of the POSITIONS.
        opacity (int): The opacity of the watermark as a percentage.
        size (int): The largest size of the watermark as a percentage of the image.

    Returns:
        Image.Image: The watermarked image in RGBA mode.
    """
    maximum_size = (max(1, image.width * size // 100), max(1, image.height * size // 100))
    if isinstance(watermark_source, str):
        watermark = create_text_watermark(watermark_source, maximum_size)
    else:
        watermark = resize_logo(watermark_source, maximum_size)
    watermark.putalpha(watermark.getchannel("A").point(lambda alpha: alpha * opacity // 100))

    watermarked_image = image.copy()
    watermarked_image.alpha_composite(watermark, calculate_watermark_position(image.size, watermark.size, position))
    return watermarked_image


def is_any_of_files(file_path, other_paths):
    """
    Checks whether a path leads to one of the given files, even when it is written differently.

    Args:
        file_path (str | Path): The path to check.
        other_paths (list[Path]): The files to compare it with.

    Returns:
        bool: True if the path leads to one of the files.
    """
    file_path = Path(file_path)
    return file_path.exists() and any(path.exists() and file_path.samefile(path) for path in other_paths)


def save_image(image, file_path):
    """
    Saves an image in the format given by the file extension.

    Args:
        image (Image.Image): The image in RGBA mode.
        file_path (str | Path): Where to save the image.

    Raises:
        ValueError: If the file extension is not supported.
        OSError: If the file cannot be written.
    """
    file_path = Path(file_path)
    image_format = SAVE_FORMATS.get(file_path.suffix.lower())
    if image_format is None:
        raise ValueError(f"Please use one of these file extensions: {', '.join(SAVE_FORMATS)}.")

    colour_profile = image.info.get("icc_profile")
    is_transparent = image.getchannel("A").getextrema()[0] < 255
    if is_transparent and image_format in FORMATS_WITHOUT_TRANSPARENCY:
        # Transparent areas would turn black without a background.
        background = Image.new("RGBA", image.size, "white")
        background.alpha_composite(image)
        image = background.convert("RGB")
    elif not is_transparent:
        image = image.convert("RGB")

    # The file is only written once the image is ready, so a failure does not leave a damaged file behind.
    image_data = BytesIO()
    image.save(image_data, format=image_format, quality=SAVE_QUALITY, icc_profile=colour_profile)
    file_path.write_bytes(image_data.getvalue())
