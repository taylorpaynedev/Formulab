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
    arr = np.array(image.convert("RGBA"))
    mask = (arr[..., 0] > 200) & (arr[..., 1] > 200) & (arr[..., 2] > 200)
    arr[mask] = (255, 255, 255, 0)  # Set alpha to 0
    return Image.fromarray(arr, "RGBA")

def formatImageToRGBA(image):
    if image.mode != 'RGBA':
        image = image.convert('RGBA')
    return image

def replaceBlackWithTransparency(image):
    arr = np.array(image.convert("RGBA"))
    mask = (arr[..., 0] < 50) & (arr[..., 1] < 50) & (arr[..., 2] < 50)
    arr[mask] = (0, 0, 0, 0)  # Set alpha to 0
    return Image.fromarray(arr, "RGBA")

def toBinaryImageArray(images, threshold=128):
    binary_images = []
    for image in images:
        grayscale_image = image.convert('L')  # Convert to grayscale
        binary_image = grayscale_image.point(lambda p: 255 if p > threshold else 0)
        binary_images.append(binary_image)
    return binary_images

# Indices covered by lines that start at `start`, repeat every `spacing`, and are `thickness` wide.
def _line_mask(size, start, spacing, thickness):
    mask = np.zeros(size, dtype=bool)
    for x in range(start, size, spacing):
        mask[x:x + thickness] = True
    return mask

# Add a position parameter to specify where to overlay the second image on the first
def vertical_lines_non_transparent(image, color,line_spacing=2, line_thickness=1, position=(0, 0)):
    src = np.array(image.convert("RGBA"))
    height, width = src.shape[:2]
    cols = _line_mask(width, position[0], line_spacing, line_thickness)
    rows = np.zeros(height, dtype=bool)
    rows[position[1]:] = True
    mask = (src[..., 3] != 0) & cols[None, :] & rows[:, None]  # Only opaque source pixels
    out = np.zeros((height, width, 4), dtype=np.uint8)
    out[mask] = (*color, 255)
    return Image.fromarray(out, "RGBA")

def horizontal_lines_non_transparent(image, color, line_spacing=2, line_thickness=1, position=(0, 0)):
    src = np.array(image.convert("RGBA"))
    height, width = src.shape[:2]
    rows = _line_mask(height, position[1], line_spacing, line_thickness)
    cols = np.zeros(width, dtype=bool)
    cols[position[0]:] = True
    mask = (src[..., 3] != 0) & rows[:, None] & cols[None, :]  # Only opaque source pixels
    out = np.zeros((height, width, 4), dtype=np.uint8)
    out[mask] = (*color, 255)
    return Image.fromarray(out, "RGBA")

def overlay_image(base_image, overlay_image, position=(0, 0)):
    base_image.paste(overlay_image, position, overlay_image.convert('RGBA'))
    return base_image
