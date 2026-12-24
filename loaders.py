import numpy as np
from PIL import Image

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
