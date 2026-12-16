import math
import os
import random
import socketpool
import time
import gc
import wifi
import adafruit_ntp
from adafruit_matrixportal.matrix import Matrix
import adafruit_imageload
import board
import displayio
import digitalio
import rtc
import supervisor
import usb_cdc
import terminalio
import rainbowio
from adafruit_display_text.label import Label

supervisor.runtime.autoreload = True

TIMEZONE = os.getenv("TIMEZONE")
if TIMEZONE != "Europe/Stockholm":
    raise ValueError('Set TIMEZONE = "Europe/Stockholm" in settings.toml')


def format_clock(clock):
    return "{:04d}-{:02d}-{:02d} {:02d}:{:02d}:{:02d}".format(
        clock.tm_year,
        clock.tm_mon,
        clock.tm_mday,
        clock.tm_hour,
        clock.tm_min,
        clock.tm_sec,
    )


def last_sunday_of_month(year, month):
    century = year // 100
    year_in_century = year % 100
    weekday = (
        31
        + 13 * (month + 1) // 5
        + year_in_century
        + year_in_century // 4
        + century // 4
        + 5 * century
    ) % 7
    return 31 - ((weekday + 6) % 7)


def is_stockholm_dst(utc_time):
    dst_starts = (3, last_sunday_of_month(utc_time.tm_year, 3), 1)
    dst_ends = (10, last_sunday_of_month(utc_time.tm_year, 10), 1)
    utc_clock = (utc_time.tm_mon, utc_time.tm_mday, utc_time.tm_hour)
    return dst_starts <= utc_clock < dst_ends


def stockholm_time(utc_time=None):
    if utc_time is None:
        utc_time = time.localtime()
    utc_seconds = time.mktime((
        utc_time.tm_year,
        utc_time.tm_mon,
        utc_time.tm_mday,
        utc_time.tm_hour,
        utc_time.tm_min,
        utc_time.tm_sec,
        utc_time.tm_wday,
        utc_time.tm_yday,
        0,
    ))
    offset = 2 * 3600 if is_stockholm_dst(utc_time) else 3600
    return time.localtime(utc_seconds + offset)


def sync_clock_from_ntp():
    ssid = os.getenv("CIRCUITPY_WIFI_SSID")
    password = os.getenv("CIRCUITPY_WIFI_PASSWORD")
    if not wifi.radio.connected:
        if not ssid or password is None:
            print("NTP sync skipped: Wi-Fi settings are missing")
            return False
        wifi.radio.connect(ssid, password, timeout=10)

    pool = socketpool.SocketPool(wifi.radio)
    ntp = adafruit_ntp.NTP(pool, tz_offset=0, socket_timeout=1)
    utc_time = ntp.datetime
    rtc.RTC().datetime = utc_time
    print("NTP time (UTC):", format_clock(utc_time))
    return True


print("RTC before NTP:", format_clock(time.localtime()))
try:
    sync_clock_from_ntp()
except (OSError, ArithmeticError) as error:
    print("NTP sync failed; retaining existing RTC:", error)
print("Countdown time (Europe/Stockholm):", format_clock(stockholm_time()))

matrix = Matrix(width=64, height=32, bit_depth=6)
display = matrix.display
image, palette = adafruit_imageload.load("xmasicons256.png")
root_group = displayio.Group()
tile_grid = displayio.TileGrid(
    image,
    pixel_shader=palette,
    width=1,
    height=1,
    tile_width=32,
    tile_height=32,
    x=0,
    y=0,
)
root_group.append(tile_grid)

countdown_labels = []
for line, y in (("0", 4), ("days", 12), ("to", 20), ("Xmas", 28)):
    label = Label(terminalio.FONT, text=line, color=0xFF0000)
    label.anchor_point = (0.5, 0.5)
    label.anchored_position = (48, y)
    countdown_labels.append(label)
    root_group.append(label)

snow_bitmap = displayio.Bitmap(64, 32, 4)
snow_palette = displayio.Palette(4)
snow_palette[0] = 0x000000
snow_palette.make_transparent(0)
snow_palette[1] = 0xB8DFFF
snow_palette[2] = 0xE2F4FF
snow_palette[3] = 0xFFFFFF
snow_grid = displayio.TileGrid(snow_bitmap, pixel_shader=snow_palette)
root_group.append(snow_grid)
blowing_source_bitmap = displayio.Bitmap(64, 32, 4)
blowing_bitmap = displayio.Bitmap(64, 32, 4)
blowing_previous_bitmap = displayio.Bitmap(64, 32, 1)
blowing_grid = displayio.TileGrid(
    blowing_bitmap,
    pixel_shader=snow_palette,
    x=64,
)
root_group.append(blowing_grid)
display.root_group = root_group

SNOW_PILE_LIMIT = 10
SNOW_BLOW_SPEED = 18
SNOW_BLOW_DURATION = 4.0
snow_piles = [[] for _ in range(64)]
rendered_snow_piles = [[] for _ in range(64)]
blowing_active = False
blowing_x = 0
original_palette = [palette[i] for i in range(len(palette))]
flakes = []
previous_flake_pixels = []
for _ in range(16):
    flakes.append([
        random.random() * 64,
        random.random() * 32,
        2.0 + random.random() * 6.0,
        random.randrange(1, 4),
        _ % 2 == 0,
    ])
last_snow_update = time.monotonic()


def fade_palette(level):
    for i, color in enumerate(original_palette):
        red = ((color >> 16) & 0xFF) * level // 8
        green = ((color >> 8) & 0xFF) * level // 8
        blue = (color & 0xFF) * level // 8
        palette[i] = (red << 16) | (green << 8) | blue


def select_icon(new_idx):
    global pending_idx, fade_direction, last_fade_step
    pending_idx = new_idx % 16
    if fade_direction == 0 and pending_idx != idx:
        fade_direction = -1
        last_fade_step = time.monotonic()


def update_fade(now):
    global idx, fade_level, fade_direction, last_fade_step
    if fade_direction == 0 or now - last_fade_step < 0.05:
        return

    last_fade_step = now
    fade_level += fade_direction
    fade_palette(fade_level)

    if fade_direction == -1 and fade_level == 0:
        idx = pending_idx
        tile_grid[0, 0] = idx
        fade_direction = 1
    elif fade_direction == 1 and fade_level == 8:
        fade_direction = 0
        if pending_idx != idx:
            fade_direction = -1


def days_until_christmas():
    now = stockholm_time()
    if (now.tm_mon, now.tm_mday) == (12, 24):
        return 0
    year = now.tm_year + ((now.tm_mon, now.tm_mday) > (12, 24))
    christmas = time.mktime((year, 12, 24, 0, 0, 0, 0, 0, 0))
    today = time.mktime((now.tm_year, now.tm_mon, now.tm_mday, 0, 0, 0, 0, 0, 0))
    return max(0, int((christmas - today) // 86400))


def settle_snow_piles():
    changed_columns = []
    while True:
        moved = False
        for column, pile in enumerate(snow_piles):
            for neighbor in (column - 1, column + 1):
                if 0 <= neighbor < 64 and len(pile) > len(snow_piles[neighbor]) + 2:
                    snow_piles[neighbor].append(pile.pop())
                    if column not in changed_columns:
                        changed_columns.append(column)
                    if neighbor not in changed_columns:
                        changed_columns.append(neighbor)
                    moved = True
                    break
        if not moved:
            return changed_columns


def draw_snow_pile_columns(columns):
    for column in columns:
        pile = snow_piles[column]
        rendered = rendered_snow_piles[column]
        pile_start = 32 - len(pile)
        rendered_start = 32 - len(rendered)
        for row in range(min(pile_start, rendered_start), 32):
            pile_offset = row - pile_start
            rendered_offset = row - rendered_start
            color = pile[pile_offset] if 0 <= pile_offset < len(pile) else 0
            old_color = rendered[rendered_offset] if 0 <= rendered_offset < len(rendered) else 0
            if color != old_color:
                snow_bitmap[column, row] = color
        rendered[:] = pile


def start_snow_blow():
    global blowing_active, blowing_x
    blowing_source_bitmap.fill(0)
    blowing_bitmap.fill(0)
    blowing_previous_bitmap.fill(0)
    for column, pile in enumerate(snow_piles):
        pile_start = 32 - len(pile)
        for offset, color in enumerate(pile):
            blowing_source_bitmap[column, pile_start + offset] = color
        pile.clear()
        rendered_snow_piles[column].clear()
    snow_bitmap.fill(0)
    blowing_x = 0
    blowing_grid.x = 0
    blowing_active = True


def update_snow_blow(delta):
    global blowing_active, blowing_x
    if not blowing_active:
        return

    blowing_x += delta
    for x in range(64):
        for y in range(32):
            if blowing_previous_bitmap[x, y]:
                blowing_bitmap[x, y] = 0
                blowing_previous_bitmap[x, y] = 0

    if blowing_x >= SNOW_BLOW_DURATION:
        blowing_active = False
        blowing_source_bitmap.fill(0)
        return

    drift = SNOW_BLOW_SPEED * blowing_x
    for source_x in range(64):
        vertical_flutter = math.sin(blowing_x * 3 + source_x * 0.25) * 0.6
        for source_y in range(32):
            color = blowing_source_bitmap[source_x, source_y]
            if color == 0:
                continue

            gust = (1 + math.sin(blowing_x * 3 + source_x * 0.18 + source_y * 0.3)) * 0.4
            x = int(round(source_x - drift - gust))
            y = int(round(source_y + vertical_flutter))
            if 0 <= x < 64 and 0 <= y < 32:
                blowing_bitmap[x, y] = color
                blowing_previous_bitmap[x, y] = 1


def update_snow(now):
    global last_snow_update
    delta = min(now - last_snow_update, 0.25)
    last_snow_update = now

    update_snow_blow(delta)

    for px, py in previous_flake_pixels:
        pile = snow_piles[px]
        pile_offset = py - (32 - len(pile))
        color = pile[pile_offset] if 0 <= pile_offset < len(pile) else 0
        snow_bitmap[px, py] = color
    previous_flake_pixels.clear()

    changed_columns = []
    current_flake_pixels = []
    for flake in flakes:
        previous_row = math.floor(flake[1])
        flake[1] += flake[2] * delta
        downward_steps = math.floor(flake[1]) - previous_row
        for _ in range(downward_steps):
            if random.random() < 0.20:
                flake[0] += random.choice((-1, 1))
        flake[0] %= 64

        x = int(round(flake[0])) % 64
        pattern = ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)) if flake[4] else ((0, 0),)
        landing_row = 32
        for dx, dy in pattern:
            column = (x + dx) % 64
            surface_row = 31 - len(snow_piles[column])
            landing_row = min(landing_row, surface_row - dy)

        if flake[1] >= landing_row:
            for dx, _ in pattern:
                column = (x + dx) % 64
                snow_piles[column].append(flake[3])
                if column not in changed_columns:
                    changed_columns.append(column)
            flake[0] = random.random() * 64
            flake[1] = -2
            if any(len(pile) >= SNOW_PILE_LIMIT for pile in snow_piles):
                start_snow_blow()
            else:
                for column in settle_snow_piles():
                    if column not in changed_columns:
                        changed_columns.append(column)
            continue

        if flake[1] >= 32:
            flake[0] = random.random() * 64
            flake[1] = -2
            continue

        y = int(round(flake[1]))
        for dx, dy in pattern:
            px = (x + dx) % 64
            py = y + dy
            if 0 <= py < 32:
                current_flake_pixels.append((px, py, flake[3]))

    draw_snow_pile_columns(changed_columns)
    for px, py, color in current_flake_pixels:
        snow_bitmap[px, py] = color
        previous_flake_pixels.append((px, py))


PROGRAM_NAMES = ("Advent Calendar", "Game of Life", "Rainbow", "Ripples", "Collision")
PROGRAM_DURATION = 20.0
ICON_CYCLE_INTERVAL = 10.0
GAME_MAX_AGE = 15
ripple_distance_lut = None
GAME_FONT = {
    " ": ("0000", "0000", "0000", "0000", "0000"),
    "A": ("0110", "1001", "1111", "1001", "1001"),
    "E": ("1111", "1000", "1110", "1000", "1111"),
    "F": ("1111", "1000", "1110", "1000", "1000"),
    "G": ("0111", "1000", "1011", "1001", "0111"),
    "I": ("1111", "0010", "0010", "0010", "1111"),
    "K": ("1001", "1010", "1100", "1010", "1001"),
    "L": ("1000", "1000", "1000", "1000", "1111"),
    "M": ("1001", "1111", "1111", "1001", "1001"),
    "N": ("1001", "1101", "1011", "1001", "1001"),
    "O": ("0110", "1001", "1001", "1001", "0110"),
    "P": ("1110", "1001", "1110", "1000", "1000"),
    "T": ("1111", "0010", "0010", "0010", "0010"),
    "U": ("1001", "1001", "1001", "1001", "0110"),
}
advent_brightness = display.brightness
mode_state = None
program_index = 0
program_started = time.monotonic()
calendar_locked = False


def seed_game_cells(text_bitmap):
    cells = [[0] * 64 for _ in range(32)]
    text_bitmap.fill(0)
    for text, top in (("PAULI TEKNIK", 8), ("GAME OF LIFE", 19)):
        left = (64 - (len(text) * 5 - 1)) // 2
        for letter in text:
            for row, pattern in enumerate(GAME_FONT[letter]):
                for column, pixel in enumerate(pattern):
                    if pixel == "1":
                        cells[top + row][left + column] = 1
                        text_bitmap[left + column, top + row] = 1
            left += 5

    added = 0
    while added < 100:
        x = random.randrange(64)
        y = random.randrange(32)
        if not cells[y][x]:
            cells[y][x] = 1
            added += 1

    return cells


def next_game_generation(cells):
    next_cells = [[0] * 64 for _ in range(32)]
    living = 0
    for y in range(32):
        for x in range(64):
            neighbors = 0
            for dy in (-1, 0, 1):
                ny = y + dy
                if 0 <= ny < 32:
                    for dx in (-1, 0, 1):
                        nx = x + dx
                        if (dx or dy) and 0 <= nx < 64 and cells[ny][nx]:
                            neighbors += 1
            previous_age = cells[y][x]
            if neighbors == 3 or (previous_age and neighbors == 2):
                age = min(previous_age + 1, GAME_MAX_AGE) if previous_age else 1
                living += 1
            else:
                age = 0
            next_cells[y][x] = age
    return next_cells, living


def game_pattern_signature(cells):
    return bytes(1 if age else 0 for row in cells for age in row)


def enter_game_of_life(now):
    bitmap = displayio.Bitmap(64, 32, GAME_MAX_AGE + 1)
    palette = displayio.Palette(GAME_MAX_AGE + 1)
    palette[0] = 0x000000
    for age in range(1, GAME_MAX_AGE + 1):
        palette[age] = rainbowio.colorwheel(age * 17)

    text_bitmap = displayio.Bitmap(64, 32, 2)
    text_palette = displayio.Palette(2)
    text_palette[0] = 0x000000
    text_palette.make_transparent(0)
    text_palette[1] = 0xA000FF
    group = displayio.Group()
    group.append(displayio.TileGrid(bitmap, pixel_shader=palette))
    text_grid = displayio.TileGrid(text_bitmap, pixel_shader=text_palette)
    group.append(text_grid)
    cells = seed_game_cells(text_bitmap)
    for y in range(32):
        for x in range(64):
            bitmap[x, y] = cells[y][x]
    return {
        "group": group,
        "bitmap": bitmap,
        "text_bitmap": text_bitmap,
        "text_grid": text_grid,
        "cells": cells,
        "intro_until": now + 1.5,
        "next_generation_at": now + 1.5,
        "previous_pattern": game_pattern_signature(cells),
        "two_back_pattern": None,
        "repeat_count": 0,
    }


def update_game_of_life(now):
    state = mode_state
    if now < state["intro_until"]:
        return
    state["text_grid"].hidden = True
    if now < state["next_generation_at"]:
        return
    state["next_generation_at"] = now + 0.12
    cells, living = next_game_generation(state["cells"])
    bitmap = state["bitmap"]
    for y in range(32):
        for x in range(64):
            bitmap[x, y] = cells[y][x]
    current_pattern = game_pattern_signature(cells)
    if current_pattern == state["previous_pattern"] or current_pattern == state["two_back_pattern"]:
        state["repeat_count"] += 1
    else:
        state["repeat_count"] = 0
    state["two_back_pattern"] = state["previous_pattern"]
    state["previous_pattern"] = current_pattern
    state["cells"] = cells

    if living == 0 or state["repeat_count"] > 10:
        state["cells"] = seed_game_cells(state["text_bitmap"])
        for y in range(32):
            for x in range(64):
                bitmap[x, y] = state["cells"][y][x]
        state["text_grid"].hidden = False
        state["intro_until"] = now + 1.5
        state["next_generation_at"] = now + 1.5
        state["previous_pattern"] = game_pattern_signature(state["cells"])
        state["two_back_pattern"] = None
        state["repeat_count"] = 0


def enter_rainbow():
    bitmap = displayio.Bitmap(64, 32, 256)
    palette = displayio.Palette(256)
    for y in range(32):
        for x in range(64):
            bitmap[x, y] = (x * 4 + y * 2) & 0xFF
    group = displayio.Group()
    group.append(displayio.TileGrid(bitmap, pixel_shader=palette))
    return {"group": group, "palette": palette, "offset": 0, "last_update": 0}


def update_rainbow(now):
    state = mode_state
    steps = int((now - state["last_update"]) / 0.03)
    if steps <= 0:
        return
    state["last_update"] += steps * 0.03
    state["offset"] = (state["offset"] + steps * 2) & 0xFF
    for i in range(256):
        state["palette"][i] = rainbowio.colorwheel((i + state["offset"]) & 0xFF)


def enter_ripples():
    global ripple_distance_lut
    bitmap_a = displayio.Bitmap(64, 32, 256)
    bitmap_b = displayio.Bitmap(64, 32, 256)
    palette = displayio.Palette(256)
    for i in range(256):
        palette[i] = rainbowio.colorwheel(i)
    grid_a = displayio.TileGrid(bitmap_a, pixel_shader=palette)
    grid_b = displayio.TileGrid(bitmap_b, pixel_shader=palette)
    grid_b.hidden = True
    group = displayio.Group()
    group.append(grid_a)
    group.append(grid_b)
    if ripple_distance_lut is None:
        ripple_distance_lut = bytearray(22001)
        for i in range(len(ripple_distance_lut)):
            ripple_distance_lut[i] = int(math.sqrt(i) * 8) & 0xFF
    return {
        "group": group,
        "bitmaps": (bitmap_a, bitmap_b),
        "grids": (grid_a, grid_b),
        "front": 0,
        "distance_lut": ripple_distance_lut,
        "x1": 10.0,
        "y1": 8.0,
        "vx1": 35.0,
        "vy1": 22.5,
        "x2": 53.0,
        "y2": 24.0,
        "vx2": -27.5,
        "vy2": -30.0,
        "frame": 0.0,
        "last_update": 0.0,
    }


def update_ripples(now):
    state = mode_state
    delta = now - state["last_update"]
    if delta < 0.03:
        return
    state["last_update"] = now
    front = state["front"]
    back = 1 - front
    bitmap = state["bitmaps"][back]
    distance_lut = state["distance_lut"]
    x1, y1 = state["x1"], state["y1"]
    x2, y2 = state["x2"], state["y2"]
    phase = int(state["frame"] * 5)
    max_distance_index = len(distance_lut) - 1
    for y in range(32):
        dy1 = y - y1
        dy2 = y - y2
        for x in range(64):
            dx1 = x - x1
            dx2 = x - x2
            d1 = dx1 * dx1 + dy1 * dy1
            d2 = dx2 * dx2 + dy2 * dy2
            if d1 < d2:
                distance_index = min(int(d1 * 4), max_distance_index)
                hue = (distance_lut[distance_index] - phase) & 0xFF
            else:
                distance_index = min(int(d2 * 4), max_distance_index)
                hue = (distance_lut[distance_index] - phase + 128) & 0xFF
            bitmap[x, y] = hue

    state["grids"][front].hidden = True
    state["grids"][back].hidden = False
    state["front"] = back

    for particle in (1, 2):
        x_key, y_key = "x" + str(particle), "y" + str(particle)
        vx_key, vy_key = "vx" + str(particle), "vy" + str(particle)
        state[x_key] += state[vx_key] * delta
        state[y_key] += state[vy_key] * delta
        if state[x_key] < 2:
            state[x_key] = 2
            state[vx_key] = abs(state[vx_key])
        elif state[x_key] > 61:
            state[x_key] = 61
            state[vx_key] = -abs(state[vx_key])
        if state[y_key] < 2:
            state[y_key] = 2
            state[vy_key] = abs(state[vy_key])
        elif state[y_key] > 29:
            state[y_key] = 29
            state[vy_key] = -abs(state[vy_key])
    state["frame"] += delta / 0.02


COLLISION_FRAME_INTERVAL = 0.04
COLLISION_CURVATURES = (
    0.008, -0.014, 0.025, -0.035, 0.048, -0.060, 0.075, -0.090,
    -0.006, 0.012, -0.020, 0.032, -0.045, 0.058, -0.072, 0.085,
)


def put_collision_pixel(bitmap, x, y, color):
    x = int(round(x))
    y = int(round(y))
    if 0 <= x < 64 and 0 <= y < 32:
        bitmap[x, y] = color


def collision_position(particle, age):
    vx, vy, curvature, _ = particle
    if abs(curvature) < 0.001:
        return 32 + vx * age, 16 + vy * age
    angle = curvature * age
    sine = math.sin(angle)
    cosine = math.cos(angle)
    x = 32 + (vx * sine + vy * (cosine - 1)) / curvature
    y = 16 + (vx * (1 - cosine) + vy * sine) / curvature
    return x, y


def draw_collision_line(bitmap, x0, y0, x1, y1, color):
    steps = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) * 2))
    for step in range(steps + 1):
        fraction = step / steps
        put_collision_pixel(
            bitmap,
            x0 + (x1 - x0) * fraction,
            y0 + (y1 - y0) * fraction,
            color,
        )


def create_collision_particles():
    curvatures = list(COLLISION_CURVATURES)
    for index in range(len(curvatures) - 1, 0, -1):
        swap_index = random.randrange(index + 1)
        curvatures[index], curvatures[swap_index] = (
            curvatures[swap_index],
            curvatures[index],
        )

    angle_offset = random.random() * 2 * math.pi
    particles = []
    for index, curvature in enumerate(curvatures):
        angle = angle_offset + index * 2 * math.pi / len(curvatures)
        angle += (random.random() - 0.5) * 0.3
        speed = (0.38 + (index % 4) * 0.10) * 2.4
        vx = math.cos(angle) * speed
        vy = math.sin(angle) * speed
        color = 2 if curvature > 0 else 3
        particles.append((vx, vy, curvature, color))
    return particles


def enter_collision():
    palette = displayio.Palette(16)
    palette[0] = 0x000000
    palette[1] = 0x304050
    palette[2] = 0x36C7FF
    palette[3] = 0xFF72D2
    palette[4] = 0xFFFFFF
    palette[15] = 0xFFFFFF
    detector = displayio.Bitmap(64, 32, 16)
    particles_bitmap = displayio.Bitmap(64, 32, 16)
    for y in range(32):
        for x in range(64):
            dx, dy = x - 32, y - 16
            distance_squared = dx * dx + dy * dy
            for radius in (5, 10, 15):
                if abs(distance_squared - radius * radius) <= radius:
                    detector[x, y] = 1
                    break
    group = displayio.Group()
    group.append(displayio.TileGrid(detector, pixel_shader=palette))
    group.append(displayio.TileGrid(particles_bitmap, pixel_shader=palette))
    return {
        "group": group,
        "particles_bitmap": particles_bitmap,
        "particles": create_collision_particles(),
        "start": time.monotonic(),
        "last_frame": -1,
    }


def update_collision(now):
    state = mode_state
    frame = int((now - state["start"]) / COLLISION_FRAME_INTERVAL) % 140
    if frame == state["last_frame"]:
        return
    bitmap = state["particles_bitmap"]
    if frame < state["last_frame"]:
        bitmap.fill(0)
        state["particles"] = create_collision_particles()
    state["last_frame"] = frame
    if frame < 55:
        left_x = 4 + frame * 0.5
        right_x = 59 - frame * 0.5
        for trail in range(1, 5):
            put_collision_pixel(bitmap, left_x - trail, 16, 1)
            put_collision_pixel(bitmap, right_x + trail, 16, 1)
        put_collision_pixel(bitmap, left_x, 16, 15)
        put_collision_pixel(bitmap, right_x, 16, 4)
    elif frame < 62:
        radius = frame - 54
        put_collision_pixel(bitmap, 32, 16, 15)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1),
                       (1, 1), (-1, 1), (1, -1), (-1, -1)):
            put_collision_pixel(bitmap, 32 + dx * radius, 16 + dy * radius, 15)
    else:
        age = frame - 62
        for particle in state["particles"]:
            x0, y0 = collision_position(particle, max(0, age - 1))
            x1, y1 = collision_position(particle, age)
            draw_collision_line(bitmap, x0, y0, x1, y1, particle[3])
            if age == 0 or age % 3 == 0:
                put_collision_pixel(bitmap, x1, y1, 15 if age % 9 == 0 else 4)


def switch_program(new_index, now):
    global mode_state, program_index, program_started, last_icon_change
    new_index %= len(PROGRAM_NAMES)
    display.root_group = displayio.Group()
    mode_state = None
    gc.collect()
    program_index = new_index
    program_started = now
    if new_index == 0:
        display.brightness = advent_brightness
        display.root_group = root_group
        select_icon(idx + 1)
        last_icon_change = now
    else:
        display.brightness = 0.3
        if new_index == 1:
            mode_state = enter_game_of_life(now)
        elif new_index == 2:
            mode_state = enter_rainbow()
            mode_state["last_update"] = now
        elif new_index == 3:
            mode_state = enter_ripples()
            mode_state["last_update"] = now
        else:
            mode_state = enter_collision()
            mode_state["start"] = now
        display.root_group = mode_state["group"]
    print("Program:", PROGRAM_NAMES[program_index])


idx = 0
serial = usb_cdc.console

last_icon_change = time.monotonic()
last_days = None
pending_idx = idx
fade_level = 8
fade_direction = 0
last_fade_step = time.monotonic()

while True:
    now = time.monotonic()
    if now - program_started >= PROGRAM_DURATION:
        switch_program(program_index + 1, now)

    if serial.in_waiting > 0:
        data = serial.read(serial.in_waiting)
        if data:
            if b"\x04" in data:
                supervisor.reload()
            if program_index == 0:
                text = data.decode("utf-8").strip()
                try:
                    num = int(text)
                    if 0 <= num <= 15:
                        select_icon(num)
                except ValueError:
                    if "n" in text.lower():
                        select_icon(idx + 1)

    if program_index == 0:
        d = days_until_christmas()
        if d != last_days:
            countdown_labels[0].text = str(d)
            last_days = d

        hue = rainbowio.colorwheel(int(now * 5) & 0xFF)
        pulse = 0.25 + 0.75 * ((math.sin(now * 2.2) + 1) / 2)
        red = int(((hue >> 16) & 0xFF) * pulse)
        green = int(((hue >> 8) & 0xFF) * pulse)
        blue = int((hue & 0xFF) * pulse)
        text_color = (red << 16) | (green << 8) | blue
        for label in countdown_labels:
            label.color = text_color
        update_snow(now)

        if fade_direction == 0 and now - last_icon_change >= ICON_CYCLE_INTERVAL:
            select_icon(idx + 1)
            last_icon_change = now
        update_fade(now)
    elif program_index == 1:
        update_game_of_life(now)
    elif program_index == 2:
        update_rainbow(now)
    elif program_index == 3:
        update_ripples(now)
    else:
        update_collision(now)

    time.sleep(0.05)