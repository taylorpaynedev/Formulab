from matplotlib import image
from PIL import Image
from geometry import rotate_image, flip_horizontal, flip_vertical
from operations import formatImageToRGBA, horizontal_lines_non_transparent, lines_horizontal, lines_vertical, dots, gif_to_frames, toBinaryImage, overlay_image, replaceBlackWithTransparency, replaceWhiteWithTransparency, vertical_lines_non_transparent
from colors import white,red,blue,green,orange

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

# Function to process a GIF and overlay it with another image
def f2(image_path, gif_path,output_path, threshold):

    image_frames = gif_to_frames(image_path) # Trying something out
    gif_frames = gif_to_frames(gif_path)
    newFrames = []
    for i in range(len(gif_frames)):
        frame1 = gif_frames[i]
        frame2 = image_frames[i % len(image_frames)]  # Loop through image frames if fewer than gif frames

        binary_image1 = toBinaryImage(frame1, threshold)
        binary_image2 = toBinaryImage(frame2, threshold)

        RGBA_image1 = formatImageToRGBA(binary_image1)
        RGBA_image2 = formatImageToRGBA(binary_image2)
        
        white_image = replaceBlackWithTransparency(RGBA_image1)
        black_image = replaceWhiteWithTransparency(RGBA_image2)

        verticalImageRed = vertical_lines_non_transparent(white_image, red, line_thickness=1)
        verticalImageGreen = vertical_lines_non_transparent(black_image, green, line_thickness=1)
        horizontalImageBlue = horizontal_lines_non_transparent(white_image, blue, line_thickness=1)
        horizontalImageWhite = horizontal_lines_non_transparent(black_image, white, line_thickness=1)

        overlayed_image_white = overlay_image(white_image, verticalImageRed, position=(0, 0))
        overlayed_image_white = overlay_image(white_image, horizontalImageBlue, position=(0, 0))
        overlayed_image_black = overlay_image(black_image, verticalImageGreen, position=(0, 0))
        overlayed_image_black = overlay_image(black_image, horizontalImageWhite, position=(0, 0))

        overlayed_image = overlay_image(overlayed_image_white, overlayed_image_black, position=(0, 0))

        newFrames.append(overlayed_image)
    print(f"Processed {len(newFrames)} frames and saved to output.gif")
    newFrames[0].save(output_path, save_all=True, append_images=newFrames[1:], optimize=False, duration=100, loop=0)

# Allows two gifs to be overlaid at once and displayed at the same time. One gif will be
# displayed in red and the other in black they will be side to side in alternating verticle lines
def verticalSplicer(gif_1_path, gif_2_path, output_path, threshold):
    target_size = (500, 500)
    gif_1_frames = gif_to_frames(gif_1_path, target_size)
    gif_2_frames = gif_to_frames(gif_2_path, target_size)
    newFrames = []

    for i in range(len(gif_1_frames)):
        frame1 = gif_1_frames[i]
        frame2 = gif_2_frames[i % len(gif_2_frames)] 

        binary_image1 = toBinaryImage(frame1, threshold)
        binary_image2 = toBinaryImage(frame2, threshold)

        RGBA_image_1 = formatImageToRGBA(binary_image1)
        RGBA_image_2 = formatImageToRGBA(binary_image2)

        image_1_black = replaceWhiteWithTransparency(RGBA_image_1)
        image_2_black = replaceWhiteWithTransparency(RGBA_image_2)

        image_1_white = replaceBlackWithTransparency(RGBA_image_1)
        image_2_white = replaceBlackWithTransparency(RGBA_image_2)

        verticalImageRed = vertical_lines_non_transparent(image_2_white, red, line_thickness=1)
        verticalImageBlue = vertical_lines_non_transparent(image_1_black, blue, line_thickness=1, position=(1, 1))
        verticalImageOrange = vertical_lines_non_transparent(image_1_white, orange, line_thickness=1, position=(1, 1))
        verticalImageGreen = vertical_lines_non_transparent(image_2_black, green, line_thickness=1)

        overlayed_image_white = overlay_image(verticalImageOrange, verticalImageBlue, position=(0, 0))
        overlayed_image_black = overlay_image(verticalImageGreen, verticalImageRed, position=(0, 0))
        
        overlayed_image = overlay_image(overlayed_image_white, overlayed_image_black, position=(0, 0))

        newFrames.append(overlayed_image)
    print(f"Processed {len(newFrames)} frames and saved to {output_path}")
    newFrames[0].save(output_path, save_all=True, append_images=newFrames[1:], optimize=False, duration=100, loop=0)
