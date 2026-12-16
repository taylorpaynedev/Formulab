import numpy as np
from PIL import Image

def rotate_image(image, angle):
    return image.rotate(angle, expand=True)

def flip_horizontal(image):
    return image.transpose(Image.FLIP_LEFT_RIGHT)

def flip_vertical(image):
    return image.transpose(Image.FLIP_TOP_BOTTOM)

def get_image_dimensions(image):
    return image.size 

def resize_image(image, new_size):
    return image.resize(new_size)

def getMiddlePoint(image):
    width, height = image.size
    print(f"Image dimensions: width={width}, height={height}")
    print(f"Middle point of the image is: ({width // 2}, {height // 2})")
    return (width // 2, height // 2)

def get_image_histogram(image):
    return image.histogram()

