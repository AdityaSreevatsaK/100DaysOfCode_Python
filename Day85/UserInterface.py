from pathlib import Path
from tkinter import *
from tkinter import filedialog, messagebox

from PIL import ImageTk

from watermark_functions import POSITIONS, SAVE_FORMATS, apply_watermark, is_any_of_files, load_image, save_image

BACKGROUND_COLOUR = "#E3F4F4"
CANVAS_COLOUR = "#C4DFDF"
TEXT_COLOUR = "#2C5F5F"
LABEL_FONT = ("Palatino Linotype", 11, "bold")
WIDGET_FONT = ("Palatino Linotype", 11, "normal")
PREVIEW_SIZE = (560, 420)
CONTROL_WIDTH = 24
TEXT_WATERMARK = "Text"
LOGO_WATERMARK = "Logo"
IMAGE_FILE_TYPES = [("Images", "*.png *.jpg *.jpeg *.webp *.bmp *.gif *.tif *.tiff"), ("All files", "*.*")]
SAVE_FILE_TYPES = [("PNG", "*.png"), ("JPEG", "*.jpg *.jpeg"), ("WebP", "*.webp"), ("Bitmap", "*.bmp")]


class UserInterface:

    def __init__(self):
        self.image = None
        self.image_path = None
        self.small_image = None
        self.logo = None
        self.logo_path = None
        self.preview_image = None

        self.window = Tk()
        self.window.title("Image Watermarking App.")
        self.window.config(padx=30, pady=30, bg=BACKGROUND_COLOUR)
        self.window.resizable(width=False, height=False)

        self.canvas = Canvas(width=PREVIEW_SIZE[0], height=PREVIEW_SIZE[1], bg=CANVAS_COLOUR, highlightthickness=0)
        self.canvas.grid(row=0, column=0, rowspan=8, padx=(0, 30))
        canvas_centre = (PREVIEW_SIZE[0] // 2, PREVIEW_SIZE[1] // 2)
        self.canvas_image = self.canvas.create_image(canvas_centre)
        self.canvas_text = self.canvas.create_text(canvas_centre, text="Open an image to get started.",
                                                   font=LABEL_FONT, fill=TEXT_COLOUR)

        self.open_button = Button(text="Open Image", font=WIDGET_FONT, width=CONTROL_WIDTH, command=self.open_image)
        self.open_button.grid(row=0, column=1, columnspan=2)

        self.watermark_type = StringVar(value=TEXT_WATERMARK)
        for column, watermark_type in enumerate((TEXT_WATERMARK, LOGO_WATERMARK), start=1):
            type_button = Radiobutton(text=watermark_type, value=watermark_type, variable=self.watermark_type,
                                      font=WIDGET_FONT, bg=BACKGROUND_COLOUR, command=self.update_preview)
            type_button.grid(row=1, column=column)

        self.add_label("Text:", row=2)
        self.text = StringVar(value="© Your Name")
        self.text.trace_add("write", self.update_preview)
        self.text_entry = Entry(textvariable=self.text, font=WIDGET_FONT)
        self.text_entry.grid(row=2, column=2)

        self.add_label("Logo:", row=3)
        self.logo_button = Button(text="Choose Logo", font=WIDGET_FONT, command=self.choose_logo)
        self.logo_button.grid(row=3, column=2, sticky="ew")

        self.add_label("Position:", row=4)
        self.position = StringVar(value=POSITIONS[-1])
        self.position_menu = OptionMenu(self.window, self.position, *POSITIONS, command=self.update_preview)
        self.position_menu.config(font=WIDGET_FONT, highlightthickness=0)
        self.position_menu.grid(row=4, column=2, sticky="ew")

        self.opacity_scale = self.add_scale("Opacity (%):", row=5, initial_value=60)
        self.size_scale = self.add_scale("Size (%):", row=6, initial_value=40)

        self.save_button = Button(text="Save Copy", font=WIDGET_FONT, width=CONTROL_WIDTH, state=DISABLED,
                                  command=self.save_copy)
        self.save_button.grid(row=7, column=1, columnspan=2)

    def add_label(self, text, row):
        """
        Method to add the label of a setting.
        """
        label = Label(self.window, text=text, font=LABEL_FONT, bg=BACKGROUND_COLOUR, fg=TEXT_COLOUR)
        label.grid(row=row, column=1, sticky="w")

    def add_scale(self, text, row, initial_value):
        """
        Method to add a labelled slider for a percentage.
        """
        self.add_label(text, row)
        scale = Scale(self.window, from_=5, to=100, orient=HORIZONTAL, font=WIDGET_FONT, bg=BACKGROUND_COLOUR,
                      highlightthickness=0)
        scale.set(initial_value)
        scale.config(command=self.update_preview)
        scale.grid(row=row, column=2, sticky="ew")
        return scale

    def ask_for_image(self, title):
        """
        Method to let the user pick an image. Returns its path and the image, or None for both.
        """
        file_path = filedialog.askopenfilename(title=title, filetypes=IMAGE_FILE_TYPES)
        if not file_path:
            return None, None
        try:
            return Path(file_path), load_image(file_path)
        except ValueError as error:
            messagebox.showerror(title="Unreadable image.", message=str(error))
            return None, None

    def open_image(self):
        """
        Method to open the image to be watermarked.
        """
        image_path, image = self.ask_for_image("Open an image")
        if image is None:
            return
        self.image_path, self.image = image_path, image
        self.small_image = image.copy()
        self.small_image.thumbnail(PREVIEW_SIZE)
        self.canvas.itemconfig(self.canvas_text, text="")
        self.save_button.config(state=NORMAL)
        self.update_preview()

    def choose_logo(self):
        """
        Method to choose the logo and switch to the logo watermark.
        """
        logo_path, logo = self.ask_for_image("Choose a logo")
        if logo is None:
            return
        self.logo_path, self.logo = logo_path, logo
        self.logo_button.config(text=logo_path.name[:CONTROL_WIDTH])
        self.watermark_type.set(LOGO_WATERMARK)
        self.update_preview()

    def get_watermark_source(self):
        """
        Method to get the text or the logo, or None if it has not been provided yet.
        """
        if self.watermark_type.get() == LOGO_WATERMARK:
            return self.logo
        return self.text.get().strip() or None

    def add_watermark_to(self, image):
        """
        Method to add the watermark to an image using the current settings.
        """
        watermark_source = self.get_watermark_source()
        if watermark_source is None:
            return image
        return apply_watermark(image, watermark_source, self.position.get(), self.opacity_scale.get(),
                               self.size_scale.get())

    def update_preview(self, *_):
        """
        Method to show the watermarked image. Tkinter passes details of the changed setting, which are not needed.
        """
        if self.image is None:
            return
        # Without a reference to the image, it would be removed from memory and the canvas would stay empty.
        self.preview_image = ImageTk.PhotoImage(self.add_watermark_to(self.small_image))
        self.canvas.itemconfig(self.canvas_image, image=self.preview_image)

    def save_copy(self):
        """
        Method to save the watermarked image as a new file.
        """
        if self.get_watermark_source() is None:
            messagebox.showerror(title="No watermark.", message="Please enter a text or choose a logo first.")
            return

        extension = self.image_path.suffix.lower() if self.image_path.suffix.lower() in SAVE_FORMATS else ".png"
        file_path = filedialog.asksaveasfilename(title="Save the watermarked copy", filetypes=SAVE_FILE_TYPES,
                                                 initialfile=f"{self.image_path.stem}_watermarked{extension}",
                                                 defaultextension=extension)
        if not file_path:
            return
        original_paths = [path for path in (self.image_path, self.logo_path) if path is not None]
        if is_any_of_files(file_path, original_paths):
            messagebox.showerror(title="Original file.",
                                 message="This would replace your original file. Please choose another name.")
            return
        try:
            save_image(self.add_watermark_to(self.image), file_path)
        except (OSError, ValueError) as error:
            messagebox.showerror(title="Not saved.", message=f"The image could not be saved.\n{error}")
        else:
            messagebox.showinfo(title="Saved.", message=f"Saved as {Path(file_path).name}.")
