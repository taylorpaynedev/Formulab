import numpy as np
from PIL import Image

def load_image_as_array(image_path):
    image = Image.open(image_path)
    return np.array(image)

def load_image_as_grayscale_array(image_path):
    image = Image.open(image_path)
    grayscale_image = image.convert('L')  # Convert to grayscale
    return np.array(grayscale_image)
