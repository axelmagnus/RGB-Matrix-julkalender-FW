import gc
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

basic_palette = displayio.Palette(5)
basic_palette[0] = 0x000000
basic_palette[1] = 0xFF0000
basic_palette[2] = 0x00FF00
basic_palette[3] = 0x0000FF
basic_palette[4] = 0xFFFFFF

quadrant_bitmap = displayio.Bitmap(WIDTH, HEIGHT, 5)
for y in range(HEIGHT):
    for x in range(WIDTH):
        if x < WIDTH // 2 and y < HEIGHT // 2:
            quadrant_bitmap[x, y] = 1
        elif x >= WIDTH // 2 and y < HEIGHT // 2:
            quadrant_bitmap[x, y] = 2
        elif x < WIDTH // 2:
            quadrant_bitmap[x, y] = 3
        else:
            quadrant_bitmap[x, y] = 4
quadrant_group = displayio.Group()
quadrant_group.append(
    displayio.TileGrid(quadrant_bitmap, pixel_shader=basic_palette)
)

stripe_bitmap = displayio.Bitmap(WIDTH, HEIGHT, 5)
for y in range(HEIGHT):
    for x in range(WIDTH):
        stripe_bitmap[x, y] = ((x // 8) % 4) + 1
stripe_group = displayio.Group()
stripe_group.append(displayio.TileGrid(stripe_bitmap, pixel_shader=basic_palette))

image, image_palette = adafruit_imageload.load("xmasicons256.png")


def make_icon_grid():
    return displayio.TileGrid(
        image,
        pixel_shader=image_palette,
        width=1,
        height=1,
        tile_width=32,
        tile_height=32,
    )


def make_labels():
    result = []
    for line, y in (("0", 4), ("days", 12), ("to", 20), ("Xmas", 28)):
        label = Label(terminalio.FONT, text=line, color=0xFF0000)
        label.anchor_point = (0.5, 0.5)
        label.anchored_position = (48, y)
        result.append(label)
    return result


icon_grid = make_icon_grid()
labels = make_labels()
calendar_group = displayio.Group()
calendar_group.append(icon_grid)
for label in labels:
    calendar_group.append(label)

layered_icon_grid = make_icon_grid()
layered_labels = make_labels()
snow_bitmap = displayio.Bitmap(WIDTH, HEIGHT, 4)
snow_palette = displayio.Palette(4)
snow_palette[0] = 0x000000
snow_palette.make_transparent(0)
snow_palette[1] = 0xB8DFFF
snow_palette[2] = 0xE2F4FF
snow_palette[3] = 0xFFFFFF
snow_grid = displayio.TileGrid(snow_bitmap, pixel_shader=snow_palette)
layered_calendar_group = displayio.Group()
layered_calendar_group.append(layered_icon_grid)
for label in layered_labels:
    layered_calendar_group.append(label)
layered_calendar_group.append(snow_grid)


def show_group(group, name, duration=5):
    display.root_group = displayio.Group()
    gc.collect()
    display.root_group = group
    display.refresh()
    print(name)
    time.sleep(duration)


frame = 0
while True:
    show_group(quadrant_group, "Group swap: red/green/blue/white quadrants")
    show_group(stripe_group, "Group swap: eight-pixel color bars")

    for icon_index in range(16):
        icon_grid[0, 0] = icon_index
        layered_icon_grid[0, 0] = icon_index
        show_group(calendar_group, "Calendar image plus labels, icon {}".format(icon_index), 2)

    show_group(layered_calendar_group, "Calendar image, labels, and transparent snow layer")
    for _ in range(80):
        snow_bitmap.fill(0)
        for flake in range(12):
            x = (flake * 11 + frame * (flake % 3 + 1)) % WIDTH
            y = (flake * 7 + frame // 2) % HEIGHT
            snow_bitmap[x, y] = flake % 3 + 1
        layered_labels[0].text = str(frame % 25)
        frame += 1
        time.sleep(0.1)

    print("Calendar layer test cycle complete")
