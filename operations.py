import numpy as np
from PIL import Image

from geometry import resize_image

def lines_horizontal(image,color, line_thickness=1):
    width, height = image.size
    for y in range(0, height, line_thickness * 2):
        for x in range(width):
            for t in range(line_thickness):
                if y + t < height:
                    image.putpixel((x, y + t), color)
    return image

def lines_vertical(image, color, line_thickness=1):
    width, height = image.size
    for x in range(0, width, line_thickness * 2):
        for y in range(height):
            for t in range(line_thickness):
                if x + t < width:
                    image.putpixel((x + t, y), color)
    return image

def dots (image, color, dot_spacing=10):
    width, height = image.size
    for y in range(0, height, dot_spacing):
        for x in range(0, width, dot_spacing):
            image.putpixel((x, y), color)
    return image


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

def toBinaryImage(image, threshold=128):
    grayscale_image = image.convert('L')  # Convert to grayscale
    binary_image = grayscale_image.point(lambda p: 255 if p > threshold else 0)
    return binary_image

def replaceWhiteWithTransparency(image):
    image = image.convert("RGBA")
    datas = image.getdata()
    newData = []
    for item in datas:
        if item[0] > 200 and item[1] > 200 and item[2] > 200:
            newData.append((255, 255, 255, 0))  # Set alpha to 0
        else:
            newData.append(item)

    image.putdata(newData)
    return image

def formatImageToRGBA(image):
    if image.mode != 'RGBA':
        image = image.convert('RGBA')
    return image

def replaceBlackWithTransparency(image):
    image = image.convert("RGBA")
    datas = image.getdata()
    newData = []
    for item in datas:
        if item[0] < 50 and item[1] < 50 and item[2] < 50:
            newData.append((0, 0, 0, 0))  # Set alpha to 0
        else:
            newData.append(item)
    image.putdata(newData)
    return image

def toBinaryImageArray(images, threshold=128):
    binary_images = []
    for image in images:
        grayscale_image = image.convert('L')  # Convert to grayscale
        binary_image = grayscale_image.point(lambda p: 255 if p > threshold else 0)
        binary_images.append(binary_image)
    return binary_images

# Add a position parameter to specify where to overlay the second image on the first
def vertical_lines_non_transparent(image, color,line_spacing=2, line_thickness=1, position=(0, 0)):
    width, height = image.size
    new_image = Image.new("RGBA", (width, height), (0, 0, 0, 0))  # Create a new transparent image
    for x in range(position[0], width, line_spacing):
        for y in range(position[1], height):
            for t in range(line_thickness):
                if x + t < width:
                    pixel = image.getpixel((x + t, y))
                    if pixel[3] != 0:  # Check if the pixel is not transparent
                        new_image.putpixel((x + t, y), color)
    return new_image

def horizontal_lines_non_transparent(image, color, line_spacing=2, line_thickness=1, position=(0, 0)):
    width, height = image.size
    new_image = Image.new("RGBA", (width, height), (0, 0, 0, 0))  # Create a new transparent image
    for y in range(position[1], height, line_spacing):
        for x in range(position[0], width):
            for t in range(line_thickness):
                if y + t < height:
                    pixel = image.getpixel((x, y + t))
                    if pixel[3] != 0:  # Check if the pixel is not transparent
                        new_image.putpixel((x, y + t), color)
    return new_image

def overlay_image(base_image, overlay_image, position=(0, 0)):
    base_image.paste(overlay_image, position, overlay_image.convert('RGBA'))
    return base_image
