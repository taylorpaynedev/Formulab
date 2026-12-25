from matplotlib import image
from PIL import Image
from geometry import rotate_image, flip_horizontal, flip_vertical
from loaders import gif_to_frames
from operations import formatImageToRGBA, horizontal_lines_non_transparent, lines_horizontal, lines_vertical, dots, toBinaryImage, overlay_image, replaceBlackWithTransparency, replaceWhiteWithTransparency, vertical_lines_non_transparent, max_line_thickness
from colors import CLASSIC, white, red, blue, green

def f1(image_path, angle):
    image = Image.open(image_path)
    image = rotate_image(image, angle)
    image = flip_horizontal(image)
    image = flip_vertical(image)
    image = lines_horizontal(image, red, line_thickness=1)
    image = lines_vertical(image, blue, line_thickness=1)
    image = dots(image, green, dot_spacing=2)
    image.show()
    image.save('output.png')

def f2_frame(frame1, frame2, threshold, palette=CLASSIC):
    binary_image1 = toBinaryImage(frame1, threshold)
    binary_image2 = toBinaryImage(frame2, threshold)

    RGBA_image1 = formatImageToRGBA(binary_image1)
    RGBA_image2 = formatImageToRGBA(binary_image2)
    
    white_image = replaceBlackWithTransparency(RGBA_image1)
    black_image = replaceWhiteWithTransparency(RGBA_image2)

    verticalImageRed = vertical_lines_non_transparent(white_image, palette.red, line_thickness=1)
    verticalImageGreen = vertical_lines_non_transparent(black_image, palette.green, line_thickness=1)
    horizontalImageBlue = horizontal_lines_non_transparent(white_image, palette.blue, line_thickness=1)
    horizontalImageWhite = horizontal_lines_non_transparent(black_image, white, line_thickness=1)

    overlayed_image_white = overlay_image(white_image, verticalImageRed, position=(0, 0))
    overlayed_image_white = overlay_image(white_image, horizontalImageBlue, position=(0, 0))
    overlayed_image_black = overlay_image(black_image, verticalImageGreen, position=(0, 0))
    overlayed_image_black = overlay_image(black_image, horizontalImageWhite, position=(0, 0))

    overlayed_image = overlay_image(overlayed_image_white, overlayed_image_black, position=(0, 0))
    return overlayed_image

# Function to process a GIF and overlay it with another image
def f2(image_path, gif_path,output_path, threshold):

    image_frames = gif_to_frames(image_path) # Trying something out
    gif_frames = gif_to_frames(gif_path)
    newFrames = []
    for i in range(len(gif_frames)):
        newFrames.append(f2_frame(gif_frames[i], image_frames[i % len(image_frames)], threshold))
    print(f"Processed {len(newFrames)} frames and saved to output.gif")
    newFrames[0].save(output_path, save_all=True, append_images=newFrames[1:], optimize=False, duration=100, loop=0)

def dual_vertical_frame(frame1, frame2, threshold, palette=CLASSIC, line_spacing=2, line_thickness=1):
    # Image 2 takes columns [0, t) of each period and image 1 takes [t, 2t), so they never touch.
    line_thickness = min(line_thickness, max_line_thickness(line_spacing))
    binary_image1 = toBinaryImage(frame1, threshold)
    binary_image2 = toBinaryImage(frame2, threshold)

    RGBA_image_1 = formatImageToRGBA(binary_image1)
    RGBA_image_2 = formatImageToRGBA(binary_image2)

    image_1_black = replaceWhiteWithTransparency(RGBA_image_1)
    image_2_black = replaceWhiteWithTransparency(RGBA_image_2)

    image_1_white = replaceBlackWithTransparency(RGBA_image_1)
    image_2_white = replaceBlackWithTransparency(RGBA_image_2)

    verticalImageRed = vertical_lines_non_transparent(image_2_white, palette.red, line_spacing=line_spacing, line_thickness=line_thickness)
    verticalImageBlue = vertical_lines_non_transparent(image_1_black, palette.blue, line_spacing=line_spacing, line_thickness=line_thickness, position=(line_thickness, 0))
    verticalImageOrange = vertical_lines_non_transparent(image_1_white, palette.orange, line_spacing=line_spacing, line_thickness=line_thickness, position=(line_thickness, 0))
    verticalImageGreen = vertical_lines_non_transparent(image_2_black, palette.green, line_spacing=line_spacing, line_thickness=line_thickness)

    overlayed_image_white = overlay_image(verticalImageOrange, verticalImageBlue, position=(0, 0))
    overlayed_image_black = overlay_image(verticalImageGreen, verticalImageRed, position=(0, 0))
    
    overlayed_image = overlay_image(overlayed_image_white, overlayed_image_black, position=(0, 0))
    return overlayed_image

def dual_horizontal_frame(frame1, frame2, threshold, palette=CLASSIC, line_spacing=2, line_thickness=1):
    """Same two-image interleave as dual_vertical_frame, but the line sets alternate by row."""
    line_thickness = min(line_thickness, max_line_thickness(line_spacing))  # same no-overlap cap as vertical
    binary_image1 = toBinaryImage(frame1, threshold)
    binary_image2 = toBinaryImage(frame2, threshold)

    RGBA_image_1 = formatImageToRGBA(binary_image1)
    RGBA_image_2 = formatImageToRGBA(binary_image2)

    image_1_black = replaceWhiteWithTransparency(RGBA_image_1)
    image_2_black = replaceWhiteWithTransparency(RGBA_image_2)

    image_1_white = replaceBlackWithTransparency(RGBA_image_1)
    image_2_white = replaceBlackWithTransparency(RGBA_image_2)

    horizontalImageRed = horizontal_lines_non_transparent(image_2_white, palette.red, line_spacing=line_spacing, line_thickness=line_thickness)
    horizontalImageBlue = horizontal_lines_non_transparent(image_1_black, palette.blue, line_spacing=line_spacing, line_thickness=line_thickness, position=(0, line_thickness))
    horizontalImageOrange = horizontal_lines_non_transparent(image_1_white, palette.orange, line_spacing=line_spacing, line_thickness=line_thickness, position=(0, line_thickness))
    horizontalImageGreen = horizontal_lines_non_transparent(image_2_black, palette.green, line_spacing=line_spacing, line_thickness=line_thickness)

    overlayed_image_white = overlay_image(horizontalImageOrange, horizontalImageBlue, position=(0, 0))
    overlayed_image_black = overlay_image(horizontalImageGreen, horizontalImageRed, position=(0, 0))

    overlayed_image = overlay_image(overlayed_image_white, overlayed_image_black, position=(0, 0))
    return overlayed_image

# Allows two gifs to be overlaid at once and displayed at the same time. One gif will be
# displayed in red and the other in black they will be side to side in alternating verticle lines
def dualVerticalSplicer(gif_1_path, gif_2_path, output_path, threshold):
    target_size = (500, 500)
    gif_1_frames = gif_to_frames(gif_1_path, target_size)
    gif_2_frames = gif_to_frames(gif_2_path, target_size)
    newFrames = []

    for i in range(len(gif_1_frames)):
        newFrames.append(dual_vertical_frame(gif_1_frames[i], gif_2_frames[i % len(gif_2_frames)], threshold))
    print(f"Processed {len(newFrames)} frames and saved to {output_path}")
    newFrames[0].save(output_path, save_all=True, append_images=newFrames[1:], optimize=False, duration=100, loop=0)

def four_way_frame(frame1, frame2, frame3, frame4, threshold, palette=CLASSIC):
    binary_image1 = toBinaryImage(frame1, threshold)
    binary_image2 = toBinaryImage(frame2, threshold)
    binary_image3 = toBinaryImage(frame3, threshold)
    binary_image4 = toBinaryImage(frame4, threshold)

    RGBA_image_1 = formatImageToRGBA(binary_image1)
    RGBA_image_2 = formatImageToRGBA(binary_image2)
    RGBA_image_3 = formatImageToRGBA(binary_image3)
    RGBA_image_4 = formatImageToRGBA(binary_image4)

    image_1_black = replaceWhiteWithTransparency(RGBA_image_1)
    image_2_black = replaceWhiteWithTransparency(RGBA_image_2)
    image_3_black = replaceWhiteWithTransparency(RGBA_image_3)
    image_4_black = replaceWhiteWithTransparency(RGBA_image_4)

    image_1_white = replaceBlackWithTransparency(RGBA_image_1)
    image_2_white = replaceBlackWithTransparency(RGBA_image_2)
    image_3_white = replaceBlackWithTransparency(RGBA_image_3)
    image_4_white = replaceBlackWithTransparency(RGBA_image_4)

    # b1 and b2 w3 and w4 will be vertial lines 
    # w1 and w2 and b3 and b4 will be horizontal lines
    b1 = vertical_lines_non_transparent(image_1_black, palette.red,2, line_thickness=1)
    w1 = horizontal_lines_non_transparent(image_1_white, palette.dark_red,2, line_thickness=1)


    b2 = vertical_lines_non_transparent(image_2_black, palette.blue,2, line_thickness=1)
    w2 = horizontal_lines_non_transparent(image_2_white, palette.dark_blue,2, line_thickness=1)

    b3 = horizontal_lines_non_transparent(image_3_black, palette.green,2, line_thickness=1)
    w3 = vertical_lines_non_transparent(image_3_white, palette.dark_green,2, line_thickness=1)

    b4 = horizontal_lines_non_transparent(image_4_black, palette.orange,2, line_thickness=1)
    w4 = vertical_lines_non_transparent(image_4_white, palette.dark_orange,2, line_thickness=1)

    overlayed_image_1 = overlay_image(b1, w1, position=(0, 0))
    overlayed_image_2 = overlay_image(b2, w2, position=(0, 0))
    overlayed_image_3 = overlay_image(b3, w3, position=(0, 0))
    overlayed_image_4 = overlay_image(b4, w4, position=(0, 0))
    overlayed_image_12 = overlay_image(overlayed_image_1, overlayed_image_2, position=(1, 1))
    overlayed_image_34 = overlay_image(overlayed_image_3, overlayed_image_4, position=(0, 0))       
    overlayed_image = overlay_image(overlayed_image_12, overlayed_image_34, position=(0, 0))
    return overlayed_image


def fourWaySplicer(gif_1_path, gif_2_path, gif_3_path, gif_4_path, output_path, threshold):
    target_size = (500, 500)
    gif_1_frames = gif_to_frames(gif_1_path, target_size)
    gif_2_frames = gif_to_frames(gif_2_path, target_size)
    gif_3_frames = gif_to_frames(gif_3_path, target_size)
    gif_4_frames = gif_to_frames(gif_4_path, target_size)
    newFrames = []

    for i in range(len(gif_1_frames)):
        newFrames.append(four_way_frame(gif_1_frames[i], gif_2_frames[i % len(gif_2_frames)],
                                        gif_3_frames[i % len(gif_3_frames)], gif_4_frames[i % len(gif_4_frames)], threshold))

    print(f"Processed {len(newFrames)} frames and saved to {output_path}")
    newFrames[0].save(output_path, save_all=True, append_images=newFrames[1:], optimize=False, duration=100, loop=0)