import time

import displayio
import rainbowio
from adafruit_matrixportal.matrix import Matrix

WIDTH = 64
HEIGHT = 32
BIT_DEPTH = 6

print("RGB Matrix diagnostic: {}x{}, bit depth {}".format(WIDTH, HEIGHT, BIT_DEPTH))
matrix = Matrix(width=WIDTH, height=HEIGHT, bit_depth=BIT_DEPTH)
display = matrix.display
display.brightness = 0.3

bitmap = displayio.Bitmap(WIDTH, HEIGHT, 256)
palette = displayio.Palette(256)
palette[0] = 0x000000
palette[1] = 0xFF0000
palette[2] = 0x00FF00
palette[3] = 0x0000FF
palette[4] = 0xFFFFFF
palette[5] = 0xFFFF00

group = displayio.Group()
group.append(displayio.TileGrid(bitmap, pixel_shader=palette))
display.root_group = group
print("Matrix initialized; starting display tests")


def pause(name, seconds=3):
    print(name)
    time.sleep(seconds)


while True:
    for color_index, name in (
        (1, "Solid red"),
        (2, "Solid green"),
        (3, "Solid blue"),
        (4, "Solid white"),
        (5, "Solid yellow"),
        (0, "Solid black"),
    ):
        bitmap.fill(color_index)
        pause(name)

    bitmap.fill(0)
    for y in range(HEIGHT):
        for x in range(WIDTH):
            if x < WIDTH // 2 and y < HEIGHT // 2:
                bitmap[x, y] = 1
            elif x >= WIDTH // 2 and y < HEIGHT // 2:
                bitmap[x, y] = 2
            elif x < WIDTH // 2:
                bitmap[x, y] = 3
            else:
                bitmap[x, y] = 4
    for y in range(5):
        for x in range(5):
            bitmap[x, y] = 4
            bitmap[WIDTH - 1 - x, y] = 5
            bitmap[x, HEIGHT - 1 - y] = 2
            bitmap[WIDTH - 1 - x, HEIGHT - 1 - y] = 3
    pause("Quadrants: TL red, TR green, BL blue, BR white; colored corner markers", 5)

    for x in range(WIDTH):
        for y in range(HEIGHT):
            bitmap[x, y] = ((x // 4) % 5) + 1
    pause("Vertical color bars, four pixels wide")

    bitmap.fill(0)
    for x in range(0, WIDTH, 8):
        for y in range(HEIGHT):
            bitmap[x, y] = 4
    for y in range(0, HEIGHT, 8):
        for x in range(WIDTH):
            bitmap[x, y] = 4
    pause("One-pixel grid every eight pixels")

    for x in range(WIDTH):
        bitmap.fill(0)
        for y in range(HEIGHT):
            bitmap[x, y] = 4
        time.sleep(0.06)
    pause("Vertical one-column sweep", 1)

    for y in range(HEIGHT):
        bitmap.fill(0)
        for x in range(WIDTH):
            bitmap[x, y] = 4
        time.sleep(0.08)
    pause("Horizontal one-row sweep", 1)

    for y in range(HEIGHT):
        for x in range(WIDTH):
            bitmap[x, y] = (x * 4 + y * 8) & 0xFF
    for offset in range(0, 256, 8):
        for i in range(256):
            palette[i] = rainbowio.colorwheel((i + offset) & 0xFF)
        time.sleep(0.1)
    pause("Palette-only color animation")

    bitmap.fill(0)
    for y in range(HEIGHT):
        for x in range(WIDTH):
            bitmap[x, y] = 1 if (x + y) % 2 == 0 else 4
    pause("One-pixel red/white checkerboard")

    print("Test cycle complete; repeating")
