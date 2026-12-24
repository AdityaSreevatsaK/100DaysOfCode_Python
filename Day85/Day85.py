from pathlib import Path
from tkinter import *
from tkinter import filedialog, messagebox

from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageTk

print("Day 85 - 100 Days of Code.")
print("Welcome to Image Watermarking App.")

BACKGROUND_COLOUR = "#E3F4F4"
TEXT_COLOUR = "#2C5F5F"
LABEL_FONT = ("Palatino Linotype", 11, "bold")
WIDGET_FONT = ("Palatino Linotype", 11, "normal")
POSITIONS = ["Top Left", "Top Right", "Centre", "Bottom Left", "Bottom Right"]
IMAGE_FILE_TYPES = [("Images", "*.png *.jpg *.jpeg *.webp *.bmp *.gif *.tif *.tiff"), ("All files", "*.*")]
SAVE_FILE_TYPES = [("PNG", "*.png"), ("JPEG", "*.jpg *.jpeg"), ("WebP", "*.webp"), ("Bitmap", "*.bmp")]
image = None
image_path = None
small_image = None
preview_image = None
logo = None
logo_path = None

try:
    watermark_font = ImageFont.truetype("pala.ttf", 100)
except OSError:
    # Palatino Linotype only comes with Windows.
    watermark_font = ImageFont.load_default(100)


def ask_for_image(title):
    """
        Method to let the user pick an image. Returns its path and the image, or None for both.
    """
    file_path = filedialog.askopenfilename(title=title, filetypes=IMAGE_FILE_TYPES)
    if not file_path:
        return None, None
    try:
        with Image.open(file_path) as opened_image:
            # Photos from phones are often stored sideways, along with a note on how to rotate them.
            return Path(file_path).resolve(), ImageOps.exif_transpose(opened_image).convert("RGBA")
    except (OSError, ValueError):
        messagebox.showerror(title="Unreadable image.",
                             message=f"'{Path(file_path).name}' could not be read as an image.")
        return None, None


def open_image():
    """
        Method to open the image to be watermarked.
    """
    global image, image_path, small_image
    new_path, new_image = ask_for_image("Open an image")
    if new_image is None:
        return
    image_path = new_path
    image = new_image
    small_image = image.copy()
    small_image.thumbnail((560, 420))
    canvas.itemconfig(canvas_text, text="")
    save_button.config(state=NORMAL)
    update_preview()


def choose_logo():
    """
        Method to choose the logo and switch to the logo watermark.
    """
    global logo, logo_path
    new_path, new_logo = ask_for_image("Choose a logo")
    if new_logo is None:
        return
    logo_path = new_path
    logo = new_logo
    logo_button.config(text=logo_path.name[:24])
    watermark_type.set("Logo")
    update_preview()


def draw_text(text, max_width, max_height):
    """
        Method to draw the text on a transparent image, as large as the given size allows.
    """
    left, top, right, bottom = watermark_font.getbbox(text)
    font_size = max(int(100 * min(max_width / (right - left), max_height / (bottom - top))), 1)
    font = watermark_font.font_variant(size=font_size)
    # The outline keeps the text readable on light and dark images.
    outline = max(font_size // 40, 1)
    left, top, right, bottom = font.getbbox(text, stroke_width=outline)
    text_image = Image.new("RGBA", (int(right - left), int(bottom - top)))
    ImageDraw.Draw(text_image).text((-left, -top), text, font=font, fill="white",
                                    stroke_width=outline, stroke_fill="black")
    return text_image


def add_watermark(picture):
    """
        Method to add the watermark to a copy of the picture. Returns None if there is no text or logo yet.
    """
    # The size is relative, so the small preview looks like the final image.
    max_width = max(picture.width * size_scale.get() // 100, 1)
    max_height = max(picture.height * size_scale.get() // 100, 1)
    text = watermark_text.get().strip()
    if watermark_type.get() == "Logo" and logo is not None:
        watermark = logo
    elif watermark_type.get() == "Text" and text != "":
        watermark = draw_text(text, max_width, max_height)
    else:
        return None
    watermark = ImageOps.contain(watermark, (max_width, max_height))
    opacity = opacity_scale.get()
    watermark.putalpha(watermark.getchannel("A").point(lambda alpha: alpha * opacity // 100))

    free_width = picture.width - watermark.width
    free_height = picture.height - watermark.height
    if position.get() == "Centre":
        x_position = free_width // 2
        y_position = free_height // 2
    else:
        # A very large watermark leaves less space than the margin.
        margin = min(picture.size) * 2 // 100
        x_position = min(margin, free_width)
        y_position = min(margin, free_height)
        if "Right" in position.get():
            x_position = free_width - x_position
        if "Bottom" in position.get():
            y_position = free_height - y_position

    watermarked_picture = picture.copy()
    watermarked_picture.alpha_composite(watermark, (x_position, y_position))
    return watermarked_picture


def update_preview(*args):
    """
        Method to show the watermarked image. Tkinter passes details of the changed setting, which are not needed.
    """
    global preview_image
    if image is None:
        return
    watermarked_image = add_watermark(small_image)
    if watermarked_image is None:
        watermarked_image = small_image
    # Without a global reference, the image would be removed from memory and the canvas would stay empty.
    preview_image = ImageTk.PhotoImage(watermarked_image)
    canvas.itemconfig(canvas_image, image=preview_image)


def save_copy():
    """
        Method to save the watermarked image as a new file.
    """
    watermarked_image = add_watermark(image)
    if watermarked_image is None:
        messagebox.showerror(title="No watermark.", message="Please enter a text or choose a logo first.")
        return

    extension = image_path.suffix.lower()
    if extension not in [".png", ".jpg", ".jpeg", ".webp", ".bmp"]:
        extension = ".png"
    file_path = filedialog.asksaveasfilename(title="Save the watermarked copy", filetypes=SAVE_FILE_TYPES,
                                             initialfile=f"{image_path.stem}_watermarked{extension}",
                                             defaultextension=extension)
    if not file_path:
        return
    if Path(file_path).resolve() in [image_path, logo_path]:
        messagebox.showerror(title="Original file.",
                             message="This would replace your original file. Please choose another name.")
        return

    if not file_path.lower().endswith((".png", ".webp")):
        # The other formats have no transparency, so transparent areas are filled with white.
        background = Image.new("RGBA", image.size, "white")
        background.alpha_composite(watermarked_image)
        watermarked_image = background.convert("RGB")
    try:
        # The colour profile keeps the colours of phone photos the same as in the original.
        watermarked_image.save(file_path, quality=95, icc_profile=image.info.get("icc_profile"))
    except (OSError, ValueError) as error:
        messagebox.showerror(title="Not saved.", message=f"The image could not be saved.\n{error}")
    else:
        messagebox.showinfo(title="Saved.", message=f"Saved as {Path(file_path).name}.")


window = Tk()
window.title("Image Watermarking App.")
window.config(padx=30, pady=30, bg=BACKGROUND_COLOUR)
window.resizable(width=False, height=False)

canvas = Canvas(width=560, height=420, bg="#C4DFDF", highlightthickness=0)
canvas_image = canvas.create_image(280, 210)
canvas_text = canvas.create_text(280, 210, text="Open an image to get started.", font=LABEL_FONT, fill=TEXT_COLOUR)
canvas.grid(row=0, column=0, rowspan=8, padx=(0, 30))

open_button = Button(text="Open Image", font=WIDGET_FONT, width=24, command=open_image)
open_button.grid(row=0, column=1, columnspan=2)

watermark_type = StringVar(value="Text")
text_button = Radiobutton(text="Text", value="Text", variable=watermark_type, font=WIDGET_FONT,
                          bg=BACKGROUND_COLOUR, command=update_preview)
text_button.grid(row=1, column=1)
logo_type_button = Radiobutton(text="Logo", value="Logo", variable=watermark_type, font=WIDGET_FONT,
                               bg=BACKGROUND_COLOUR, command=update_preview)
logo_type_button.grid(row=1, column=2)

for row, label_text in enumerate(["Text:", "Logo:", "Position:", "Opacity (%):", "Size (%):"], start=2):
    label = Label(text=label_text, font=LABEL_FONT, bg=BACKGROUND_COLOUR, fg=TEXT_COLOUR)
    label.grid(row=row, column=1, sticky="w")

watermark_text = StringVar(value="© Your Name")
watermark_text.trace_add("write", update_preview)
text_entry = Entry(textvariable=watermark_text, font=WIDGET_FONT)
text_entry.grid(row=2, column=2)

logo_button = Button(text="Choose Logo", font=WIDGET_FONT, command=choose_logo)
logo_button.grid(row=3, column=2, sticky="ew")

position = StringVar(value="Bottom Right")
position_menu = OptionMenu(window, position, *POSITIONS, command=update_preview)
position_menu.config(font=WIDGET_FONT, highlightthickness=0)
position_menu.grid(row=4, column=2, sticky="ew")

opacity_scale = Scale(from_=5, to=100, orient=HORIZONTAL, font=WIDGET_FONT, bg=BACKGROUND_COLOUR,
                      highlightthickness=0, command=update_preview)
opacity_scale.set(60)
opacity_scale.grid(row=5, column=2, sticky="ew")

size_scale = Scale(from_=5, to=100, orient=HORIZONTAL, font=WIDGET_FONT, bg=BACKGROUND_COLOUR,
                   highlightthickness=0, command=update_preview)
size_scale.set(40)
size_scale.grid(row=6, column=2, sticky="ew")

save_button = Button(text="Save Copy", font=WIDGET_FONT, width=24, state=DISABLED, command=save_copy)
save_button.grid(row=7, column=1, columnspan=2)

window.mainloop()
