import time

import adafruit_imageload
import displayio
import terminalio
from adafruit_display_text.label import Label
from adafruit_matrixportal.matrix import Matrix

WIDTH = 64
HEIGHT = 32

print("Calendar layer diagnostic starting")
matrix = Matrix(width=WIDTH, height=HEIGHT, bit_depth=6)
display = matrix.display
display.brightness = 0.3
print("Display auto_refresh:", display.auto_refresh)

background_bitmap = displayio.Bitmap(WIDTH, HEIGHT, 5)
background_palette = displayio.Palette(5)
background_palette[0] = 0x000000
background_palette[1] = 0xFF0000
background_palette[2] = 0x00FF00
background_palette[3] = 0x0000FF
background_palette[4] = 0xFFFFFF
background_grid = displayio.TileGrid(
    background_bitmap, pixel_shader=background_palette
)

image, image_palette = adafruit_imageload.load("xmasicons256.png")
icon_grid = displayio.TileGrid(
    image,
    pixel_shader=image_palette,
    width=1,
    height=1,
    tile_width=32,
    tile_height=32,
)
icon_grid.hidden = True

labels_group = displayio.Group()
labels_group.hidden = True
labels = []
for line, y in (("0", 4), ("days", 12), ("to", 20), ("Xmas", 28)):
    label = Label(terminalio.FONT, text=line, color=0xFF0000)
    label.anchor_point = (0.5, 0.5)
    label.anchored_position = (48, y)
    labels.append(label)
    labels_group.append(label)

snow_bitmap = displayio.Bitmap(WIDTH, HEIGHT, 4)
snow_palette = displayio.Palette(4)
snow_palette[0] = 0x000000
snow_palette.make_transparent(0)
snow_palette[1] = 0xB8DFFF
snow_palette[2] = 0xE2F4FF
snow_palette[3] = 0xFFFFFF
snow_grid = displayio.TileGrid(snow_bitmap, pixel_shader=snow_palette)
snow_grid.hidden = True

root_group = displayio.Group()
root_group.append(background_grid)
root_group.append(icon_grid)
root_group.append(labels_group)
root_group.append(snow_grid)
display.root_group = root_group


def show(name, seconds=3):
    display.refresh()
    print(name)
    time.sleep(seconds)


while True:
    for color_index, name in (
        (1, "In-place bitmap: solid red"),
        (2, "In-place bitmap: solid green"),
        (3, "In-place bitmap: solid blue"),
        (4, "In-place bitmap: solid white"),
        (0, "In-place bitmap: solid black"),
    ):
        background_bitmap.fill(color_index)
        show(name)

    for y in range(HEIGHT):
        for x in range(WIDTH):
            if x < WIDTH // 2 and y < HEIGHT // 2:
                background_bitmap[x, y] = 1
            elif x >= WIDTH // 2 and y < HEIGHT // 2:
                background_bitmap[x, y] = 2
            elif x < WIDTH // 2:
                background_bitmap[x, y] = 3
            else:
                background_bitmap[x, y] = 4
    show("In-place bitmap: red/green/blue/white quadrants")

    background_bitmap.fill(0)
    icon_grid.hidden = False
    labels_group.hidden = False
    show("One persistent root group: calendar image and labels")

    for icon_index in range(16):
        icon_grid[0, 0] = icon_index
        labels[0].text = str(icon_index)
        show("In-place calendar icon update: {}".format(icon_index), 1)

    snow_grid.hidden = False
    for frame in range(40):
        snow_bitmap.fill(0)
        for flake in range(12):
            x = (flake * 11 + frame * (flake % 3 + 1)) % WIDTH
            y = (flake * 7 + frame // 2) % HEIGHT
            snow_bitmap[x, y] = flake % 3 + 1
        show("In-place snow overlay frame {}".format(frame), 0.1)

    snow_grid.hidden = True
    icon_grid.hidden = True
    labels_group.hidden = True
    show("One persistent root group: base bitmap only")
