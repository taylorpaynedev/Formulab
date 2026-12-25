"""Minimal window: up to four source images, a formula picker, and a live result.

Run it with:

    python gui.py
"""

import queue
import threading
import time
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageDraw, ImageTk

from loaders import gif_to_frames
from colors import PALETTES
from operations import max_line_thickness
from formula_catalog import FORMULAS, SOURCE_KEYS, chosen_sources, combine, frames_at, input_count, is_still, result_frames

FRAME_SIZE = (500, 500)  # same size the file-based formulas use
SHOW_SIZE = (240, 240)   # on-screen size of each display
DELAY_MS = 100           # same frame duration the formulas save with
POLL_MS = 15             # how often the window checks for new frames
MIN_SPACING = 2         # the dual splicer interleaves two sets of lines, so it needs at least 2
MAX_SPACING = 50

FILE_TYPES = [("Images", "*.gif *.png *.jpg *.jpeg *.bmp"), ("All files", "*.*")]
SAVE_TYPES = [("GIF", "*.gif")]


def render(frame):
    """Composite a frame onto white and shrink it for the screen. Safe off the UI thread."""
    rgba = frame.convert("RGBA")
    background = Image.new("RGBA", rgba.size, "white")  # transparent pixels show as white
    background.alpha_composite(rgba)
    return background.resize(SHOW_SIZE)


def placeholder(text):
    """A gray box with a short hint, shown in the result slot until there is a result."""
    image = Image.new("RGB", SHOW_SIZE, "gray")
    ImageDraw.Draw(image).multiline_text((12, 12), text, fill="white", spacing=6)
    return image


class App:
    def __init__(self, root):
        self.root = root
        root.title("Pixel Formulas")
        self.sources = {n: None for n in SOURCE_KEYS}  # lists of PIL frames
        self.photos = {}                   # keep Tk image references alive
        self.generation = 0                # bumped on every restart; older work is ignored
        self.updates = queue.Queue()       # (generation, {screen: pic}) or (generation, exception)
        self.saves = queue.Queue()         # ("saved", path) or ("error", exception) from write_gif
        self.formula = tk.StringVar(value=next(iter(FORMULAS)))
        self.palette = tk.StringVar(value=next(iter(PALETTES)))
        self.blank = Image.new("RGB", SHOW_SIZE, "gray")

        # Settings that affect the whole result sit in a toolbar across the top.
        toolbar = tk.Frame(root)
        toolbar.pack(padx=10, pady=(10, 0), anchor="w")
        tk.Label(toolbar, text="Formula").pack(side=tk.LEFT)
        ttk.Combobox(toolbar, textvariable=self.formula, values=list(FORMULAS), state="readonly", width=20).pack(side=tk.LEFT, padx=(5, 15))
        tk.Label(toolbar, text="Color palette").pack(side=tk.LEFT)
        ttk.Combobox(toolbar, textvariable=self.palette, values=list(PALETTES), state="readonly", width=12).pack(side=tk.LEFT, padx=5)
        for widget in toolbar.winfo_children():
            if isinstance(widget, ttk.Combobox):
                widget.bind("<<ComboboxSelected>>", lambda _event: self.restart())
        self.spacing = tk.StringVar(value=str(MIN_SPACING))
        self.spacing_box = tk.Frame(toolbar)  # shown only for the dual vertical splicer
        tk.Label(self.spacing_box, text="Line spacing").pack(side=tk.LEFT, padx=(15, 5))
        spin = tk.Spinbox(self.spacing_box, from_=MIN_SPACING, to=MAX_SPACING, width=4,
                          textvariable=self.spacing, command=self.restart)
        spin.pack(side=tk.LEFT)
        spin.bind("<Return>", lambda _event: self.restart())
        spin.bind("<FocusOut>", lambda _event: self.restart())
        self.thickness = tk.StringVar(value="1")
        tk.Label(self.spacing_box, text="Line thickness").pack(side=tk.LEFT, padx=(15, 5))
        thick = tk.Spinbox(self.spacing_box, from_=1, to=MAX_SPACING, width=4,
                           textvariable=self.thickness, command=self.restart)
        thick.pack(side=tk.LEFT)
        thick.bind("<Return>", lambda _event: self.restart())
        thick.bind("<FocusOut>", lambda _event: self.restart())

        row = tk.Frame(root)
        row.pack(padx=10, pady=10)

        self.screens = {}
        self.buttons = {}
        for key in SOURCE_KEYS + ("out",):  # four inputs, then the result
            self.screens[key] = tk.Label(row)
            self.show(key, self.blank)
        for n in SOURCE_KEYS:
            self.buttons[n] = tk.Button(row, text=f"Select image {n}", command=lambda n=n: self.select(n))
        self.save_button = tk.Button(row, text="Save GIF", command=self.save)

        self.restart()  # shows the start-up hint and disables Save until inputs are chosen
        root.after(POLL_MS, self.poll)

    def layout(self, count):
        """Show only the inputs the current formula uses. Select buttons sit under each input; Save sits under the result."""
        for n in SOURCE_KEYS:
            if n <= count:
                self.screens[n].grid(row=1, column=n - 1, padx=5)
                self.buttons[n].grid(row=2, column=n - 1, pady=5)
            else:
                self.screens[n].grid_remove()
                self.buttons[n].grid_remove()
        self.screens["out"].grid(row=1, column=count, padx=5)
        self.save_button.grid(row=2, column=count, padx=5, pady=5, sticky="ew")  # under the result

    def select(self, n):
        path = filedialog.askopenfilename(parent=self.root, filetypes=FILE_TYPES)
        if not path:
            return
        try:
            self.sources[n] = gif_to_frames(path, FRAME_SIZE)
        except OSError as exc:
            messagebox.showerror("Could not open image", str(exc), parent=self.root)
            return
        self.show(n, render(self.sources[n][0]))  # show the picked image right away
        self.restart()

    def line_spacing(self):
        """The spacing from the box, clamped to a valid value. Bad text falls back to the minimum."""
        try:
            value = int(self.spacing.get())
        except ValueError:
            value = MIN_SPACING
        value = min(max(value, MIN_SPACING), MAX_SPACING)
        self.spacing.set(str(value))
        return value

    def line_thickness(self):
        """The thickness from the box. Capped at half the spacing so the two line sets never overlap."""
        try:
            value = int(self.thickness.get())
        except ValueError:
            value = 1
        value = min(max(value, 1), max_line_thickness(self.line_spacing()))
        self.thickness.set(str(value))
        return value

    def restart(self):
        self.generation += 1
        if self.formula.get() in ("Dual vertical splicer", "Dual horizontal splicer"):
            self.spacing_box.pack(side=tk.LEFT)
        else:
            self.spacing_box.pack_forget()
        self.layout(input_count(self.formula.get()))
        sources = chosen_sources(self.sources, self.formula.get())
        if sources is None:
            count = input_count(self.formula.get())
            missing = [str(n) for n in SOURCE_KEYS[:count] if self.sources[n] is None]
            self.show("out", placeholder(f"Select image {' and '.join(missing)} to begin"))
            self.save_button.config(state=tk.DISABLED)
            return
        self.save_button.config(state=tk.NORMAL)
        threading.Thread(
            target=self.animate,
            args=(self.generation, sources, self.formula.get(), PALETTES[self.palette.get()], self.line_spacing(), self.line_thickness()),
            daemon=True,
        ).start()

    def animate(self, generation, sources, formula_name, palette, line_spacing, line_thickness):
        """Runs on a worker thread. Builds frames and queues them; never touches Tk."""
        still = is_still(sources)
        i = 0
        while self.generation == generation:
            frames = frames_at(sources, i)
            try:
                pics = {n: render(f) for n, f in zip(SOURCE_KEYS, frames)}
                pics["out"] = render(combine(formula_name, frames, palette, line_spacing, line_thickness))
            except Exception as exc:
                self.updates.put((generation, exc))
                return
            self.updates.put((generation, pics))
            if still:
                return  # still images: one result is the whole animation
            i += 1
            time.sleep(DELAY_MS / 1000)

    def save(self):
        sources = chosen_sources(self.sources, self.formula.get())
        if sources is None:
            messagebox.showinfo("Nothing to save", "Select the images this formula needs first.", parent=self.root)
            return
        path = filedialog.asksaveasfilename(parent=self.root, defaultextension=".gif", filetypes=SAVE_TYPES)
        if not path:
            return
        threading.Thread(
            target=self.write_gif,
            args=(path, sources, self.formula.get(), PALETTES[self.palette.get()], self.line_spacing(), self.line_thickness()),
            daemon=True,
        ).start()

    def write_gif(self, path, sources, formula_name, palette, line_spacing, line_thickness):
        """Runs on a worker thread. Writes one loop of the result, the same frame count the file formulas use."""
        try:
            frames = result_frames(sources, formula_name, palette, line_spacing, line_thickness)
            frames[0].save(path, save_all=True, append_images=frames[1:], optimize=False, duration=DELAY_MS, loop=0)
        except Exception as exc:
            self.saves.put(("error", exc))
            return
        self.saves.put(("saved", path))

    def poll(self):
        """Runs on the UI thread. Shows the newest frame from the current run."""
        while True:
            try:
                kind, value = self.saves.get_nowait()
            except queue.Empty:
                break
            if kind == "saved":
                messagebox.showinfo("Saved", f"Saved to {value}", parent=self.root)
            else:
                messagebox.showerror("Could not save", str(value), parent=self.root)
        latest = None
        while True:
            try:
                generation, result = self.updates.get_nowait()
            except queue.Empty:
                break
            if generation != self.generation:
                continue  # left over from a run that was replaced
            if isinstance(result, Exception):
                messagebox.showerror("Could not build frame", str(result), parent=self.root)
                continue
            latest = result
        if latest is not None:
            for key, pic in latest.items():
                self.show(key, pic)
        self.root.after(POLL_MS, self.poll)

    def show(self, key, image):
        photo = ImageTk.PhotoImage(image)
        self.photos[key] = photo
        self.screens[key].config(image=photo)


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
