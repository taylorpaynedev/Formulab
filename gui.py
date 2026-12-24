"""Minimal window: up to four source images, a formula picker, and a live result.

Run it with:

    python gui.py
"""

import queue
import threading
import time
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageTk

from operations import gif_to_frames
from formula_catalog import FORMULAS, SOURCE_KEYS, chosen_sources, combine, frames_at, input_count, is_still, result_frames

FRAME_SIZE = (500, 500)  # same size the file-based formulas use
SHOW_SIZE = (240, 240)   # on-screen size of each display
DELAY_MS = 100           # same frame duration the formulas save with
POLL_MS = 15             # how often the window checks for new frames

FILE_TYPES = [("Images", "*.gif *.png *.jpg *.jpeg *.bmp"), ("All files", "*.*")]
SAVE_TYPES = [("GIF", "*.gif")]


def render(frame):
    """Composite a frame onto white and shrink it for the screen. Safe off the UI thread."""
    rgba = frame.convert("RGBA")
    background = Image.new("RGBA", rgba.size, "white")  # transparent pixels show as white
    background.alpha_composite(rgba)
    return background.resize(SHOW_SIZE)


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
        self.blank = Image.new("RGB", SHOW_SIZE, "gray")

        row = tk.Frame(root)
        row.pack(padx=10, pady=10)

        self.screens = {}
        self.buttons = {}
        for key in SOURCE_KEYS + ("out",):  # four inputs, then the result
            self.screens[key] = tk.Label(row)
            self.show(key, self.blank)
        for n in SOURCE_KEYS:
            self.buttons[n] = tk.Button(row, text=f"Select image {n}", command=lambda n=n: self.select(n))

        self.controls = tk.Frame(row)  # next to the result display: formula picker, then Save
        picker = ttk.Combobox(self.controls, textvariable=self.formula, values=list(FORMULAS), state="readonly", width=16)
        picker.pack(side=tk.LEFT)
        picker.bind("<<ComboboxSelected>>", lambda _event: self.restart())
        tk.Button(self.controls, text="Save", command=self.save).pack(side=tk.LEFT, padx=(5, 0))

        self.layout(input_count(self.formula.get()))
        root.after(POLL_MS, self.poll)

    def layout(self, count):
        """Show only the inputs the current formula uses; the result and controls follow them."""
        for n in SOURCE_KEYS:
            if n <= count:
                self.screens[n].grid(row=0, column=n - 1, padx=5)
                self.buttons[n].grid(row=1, column=n - 1, pady=5)
            else:
                self.screens[n].grid_remove()
                self.buttons[n].grid_remove()
        self.screens["out"].grid(row=0, column=count, padx=5)
        self.controls.grid(row=1, column=count, pady=5)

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

    def restart(self):
        self.generation += 1
        self.layout(input_count(self.formula.get()))
        sources = chosen_sources(self.sources, self.formula.get())
        if sources is None:
            return
        threading.Thread(
            target=self.animate,
            args=(self.generation, sources, self.formula.get()),
            daemon=True,
        ).start()

    def animate(self, generation, sources, formula_name):
        """Runs on a worker thread. Builds frames and queues them; never touches Tk."""
        still = is_still(sources)
        i = 0
        while self.generation == generation:
            frames = frames_at(sources, i)
            try:
                pics = {n: render(f) for n, f in zip(SOURCE_KEYS, frames)}
                pics["out"] = render(combine(formula_name, frames))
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
            args=(path, sources, self.formula.get()),
            daemon=True,
        ).start()

    def write_gif(self, path, sources, formula_name):
        """Runs on a worker thread. Writes one loop of the result, the same frame count the file formulas use."""
        try:
            frames = result_frames(sources, formula_name)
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
