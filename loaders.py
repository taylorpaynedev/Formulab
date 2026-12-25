import numpy as np
from PIL import Image

from geometry import resize_image

def load_image(image_path):
    return Image.open(image_path)

def display_image(image):
    image.show()

def save_image(image, save_path):
    image.save(save_path)

def load_image_as_array(image_path):
    image = Image.open(image_path)
    return np.array(image)

def load_image_as_grayscale_array(image_path):
    image = Image.open(image_path)
    grayscale_image = image.convert('L')  # Convert to grayscale
    return np.array(grayscale_image)

def gif_to_frames(gif_path, target_size=None):
    gif = Image.open(gif_path)
    frames = []
    try:
        while True:
            frames.append(gif.copy())
            if target_size:
                frames[-1] = resize_image(frames[-1], target_size)
            gif.seek(len(frames))  # Move to the next frame
    except EOFError:
        pass  # End of sequence
    return frames
