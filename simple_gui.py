"""Minimal window: two source images, a formula picker, and a live result.

Run it with:

    python simple_gui.py
"""

import queue
import threading
import time
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageTk

from formulas import dual_vertical_frame, f2_frame
from operations import gif_to_frames

FRAME_SIZE = (500, 500)  # same size the file-based formulas use
SHOW_SIZE = (300, 300)   # on-screen size of each display
THRESHOLD = 100          # same threshold main.py uses
DELAY_MS = 100           # same frame duration the formulas save with
POLL_MS = 15             # how often the window checks for new frames

# Each formula takes one frame of image 1 and one frame of image 2.
FORMULAS = {
    "Dual vertical splicer": lambda a, b: dual_vertical_frame(a, b, THRESHOLD),
    "GIF overlay (f2)": lambda a, b: f2_frame(b, a, THRESHOLD),  # f2 takes the GIF frame first
}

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
        self.sources = {1: None, 2: None}  # lists of PIL frames
        self.photos = {}                   # keep Tk image references alive
        self.generation = 0                # bumped on every restart; older work is ignored
        self.updates = queue.Queue()       # (generation, (pic1, pic2, result)) or (generation, exception)
        self.saves = queue.Queue()         # ("saved", path) or ("error", exception) from write_gif
        self.formula = tk.StringVar(value=next(iter(FORMULAS)))

        row = tk.Frame(root)
        row.pack(padx=10, pady=10)

        blank = Image.new("RGB", SHOW_SIZE, "gray")
        self.screens = {}
        for col, key in enumerate((1, 2, 3)):
            photo = ImageTk.PhotoImage(blank)
            self.photos[key] = photo
            label = tk.Label(row, image=photo)
            label.grid(row=0, column=col, padx=5)
            self.screens[key] = label

        for col, n in ((0, 1), (1, 2)):
            tk.Button(row, text=f"Select image {n}", command=lambda n=n: self.select(n)).grid(row=1, column=col, pady=5)

        controls = tk.Frame(row)  # under the third display: formula picker, then Save
        controls.grid(row=1, column=2, pady=5)
        picker = ttk.Combobox(controls, textvariable=self.formula, values=list(FORMULAS), state="readonly", width=16)
        picker.pack(side=tk.LEFT)
        picker.bind("<<ComboboxSelected>>", lambda _event: self.restart())
        tk.Button(controls, text="Save", command=self.save).pack(side=tk.LEFT, padx=(5, 0))

        root.after(POLL_MS, self.poll)

    def select(self, n):
        path = filedialog.askopenfilename(parent=self.root, filetypes=FILE_TYPES)
        if not path:
            return
        try:
            self.sources[n] = gif_to_frames(path, FRAME_SIZE)
        except OSError as exc:
            messagebox.showerror("Could not open image", str(exc), parent=self.root)
            return
        self.restart()

    def restart(self):
        self.generation += 1
        first, second = self.sources[1], self.sources[2]
        if first is None or second is None:
            return
        threading.Thread(
            target=self.animate,
            args=(self.generation, first, second, self.formula.get()),
            daemon=True,
        ).start()

    def animate(self, generation, first, second, formula_name):
        """Runs on a worker thread. Builds frames and queues them; never touches Tk."""
        combine = FORMULAS[formula_name]
        still = len(first) == 1 and len(second) == 1
        i = 0
        while self.generation == generation:
            a = first[i % len(first)]
            b = second[i % len(second)]
            try:
                pics = (render(a), render(b), render(combine(a, b)))
            except Exception as exc:
                self.updates.put((generation, exc))
                return
            self.updates.put((generation, pics))
            if still:
                return  # still images: one result is the whole animation
            i += 1
            time.sleep(DELAY_MS / 1000)

    def save(self):
        first, second = self.sources[1], self.sources[2]
        if first is None or second is None:
            messagebox.showinfo("Nothing to save", "Select both images first.", parent=self.root)
            return
        path = filedialog.asksaveasfilename(parent=self.root, defaultextension=".gif", filetypes=SAVE_TYPES)
        if not path:
            return
        threading.Thread(
            target=self.write_gif,
            args=(path, first, second, self.formula.get()),
            daemon=True,
        ).start()

    def write_gif(self, path, first, second, formula_name):
        """Runs on a worker thread. Writes one loop of the result, the same frame count the file formulas use."""
        combine = FORMULAS[formula_name]
        try:
            frames = [combine(first[i], second[i % len(second)]) for i in range(len(first))]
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
            for key, pic in zip((1, 2, 3), latest):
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
