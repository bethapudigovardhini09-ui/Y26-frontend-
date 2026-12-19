
import tkinter as tk
from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

# ---------------- SETTINGS ----------------

PHOTO = "photo.jpg"

COLS = 110
CHAR_ASPECT = 0.55

FONT = ("Consolas", 8, "bold")

BACKGROUND = "black"
FOREGROUND = "#00E5C8"

RAMP = "@%#*+=-:. "

REVEAL_SPEED = 25  # milliseconds between rows

# -------------------------------------------


def make_ascii(image_path):

    # Open the image
    img = Image.open(image_path).convert("RGB")

    # Remove a little of the outer border
    width, height = img.size

    img = img.crop((
        int(width * 0.02),
        int(height * 0.02),
        int(width * 0.98),
        int(height * 0.98)
    ))

    # Convert to grayscale
    img = ImageOps.grayscale(img)

    # Improve contrast and details
    img = ImageOps.autocontrast(img)
    img = ImageEnhance.Contrast(img).enhance(1.5)
    img = img.filter(ImageFilter.UnsharpMask(
        radius=1,
        percent=150,
        threshold=3
    ))

    # Calculate correct character proportions
    width, height = img.size

    rows = int(
        (height / width) * COLS * CHAR_ASPECT
    )

    # Resize image
    img = img.resize(
        (COLS, rows),
        Image.Resampling.LANCZOS
    )

    pixels = img.load()

    ascii_lines = []

    # Convert every pixel into a character
    for y in range(rows):

        line = ""

        for x in range(COLS):

            brightness = pixels[x, y]

            index = int(
                brightness / 255 * (len(RAMP) - 1)
            )

            line += RAMP[index]

        ascii_lines.append(line)

    return ascii_lines


# ---------------- ANIMATION ----------------


def main():

    image_path = Path(__file__).parent / PHOTO

    if not image_path.exists():
        print("ERROR: photo.jpg not found!")
        print("Keep photo.jpg in the same folder as v.py")
        return

    ascii_art = make_ascii(image_path)

    # Create window
    root = tk.Tk()

    root.title("ASCII PORTRAIT")
    root.configure(bg=BACKGROUND)

    root.geometry("1000x760")

    # Create text area
    display = tk.Text(
        root,
        bg=BACKGROUND,
        fg=FOREGROUND,
        font=FONT,
        borderwidth=0,
        highlightthickness=0,
        padx=10,
        pady=10,
        wrap="none",
        cursor="arrow"
    )

    display.pack(
        expand=True,
        fill="both"
    )

    display.configure(state="disabled")

    # Reveal portrait row by row
    current_row = 0

    def reveal():

        nonlocal current_row

        if current_row < len(ascii_art):

            display.configure(state="normal")

            display.insert(
                "end",
                ascii_art[current_row] + "\n"
            )

            display.configure(state="disabled")

            current_row += 1

            display.see("end")

            root.after(REVEAL_SPEED, reveal)

    root.after(500, reveal)

    root.mainloop()


if __name__ == "__main__":
    main()
