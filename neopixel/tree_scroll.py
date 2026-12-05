#!/usr/bin/env python3
# Draws a Christmas tree with twinkling lights on a 50-pixel NeoPixel grid,
# then scrolls it sideways. Uses the same SPI wiring and settings as the
# pibooth neopixel plugin.
#
# Run with: python3 tree_scroll.py [-c] [-s] [--ho]
# Stop pibooth first: only one program can drive the LEDs at a time.

import time
import random
import argparse

import board
import neopixel_spi

# LED strip configuration (same as the pibooth plugin):
LED_COUNT = 50
LED_BRIGHTNESS = 0.2       # 0.0 to 1.0
LED_BPP = 3                # 3 for RGB strips, 4 for RGBW
LED_ORDER = neopixel_spi.RGB
LED_BIT0 = 0b10000000

# Physical layout of the grid: LAYOUT[row][col] is the LED number at that spot,
# or None where there is no LED. Row 0 is the top. The strip snakes back and
# forth, which is why every other row runs backwards.
LAYOUT = [
    [41,   42,   43, 44, 45, 46, 47, 48,   49],
    [40,   39,   38, 37, 36, 35, 34, 33,   32],
    [23,   24,   25, 26, 27, 28, 29, 30,   31],
    [22,   21,   20, 19, 18, 17, 16, 15,   14],
    [5,     6,    7,  8,  9, 10, 11, 12,   13],
    [None, None,  4,  3,  2,  1,  0, None, None],
]
WIDTH = len(LAYOUT[0])
HEIGHT = len(LAYOUT)

# Background color, used for every '.' in a picture. Dark blue night sky.
BACKGROUND = (0, 0, 20)
SNOW = (60, 60, 60)

# One character per pixel. '.' is the background and '*' is a twinkling light.
PALETTE = {
    '.': BACKGROUND,
    'R': (255, 0, 0),
    'G': (0, 150, 0),
    'B': (0, 0, 255),
    'Y': (255, 180, 0),
    'T': (100, 40, 0),     # Brown trunk
    'W': (255, 255, 255),
}

# Colors a '*' light picks from at random on every frame.
LIGHT_COLORS = [
    (255, 0, 0),
    (0, 0, 255),
    (255, 180, 0),
    (255, 0, 180),
    (255, 255, 255),
]

# The picture, drawn the same way it looks in the spreadsheet.
TREE = [
    "....Y....",
    "...G*G...",
    "..GG*GG..",
    ".G*GGG*G.",
    "GGG*GG*GG",
    "....T....",
]

# "HO HO HO!" from the second spreadsheet layout.
HOHOHO = [
    "R.R.RRR..R.R.RRR..R.R.RRR.R",
    "R.R.R.R..R.R.R.R..R.R.R.R.R",
    "RRR.R.R..RRR.R.R..RRR.R.R.R",
    "R.R.R.R..R.R.R.R..R.R.R.R..",
    "R.R.RRR..R.R.RRR..R.R.RRR.R",
    "...........................",
]


class Snowfall:
    """A few snowflakes drifting down the background, behind the picture."""

    def __init__(self, flakes=4):
        self.flakes = [[random.randrange(HEIGHT), random.randrange(WIDTH)]
                       for _ in range(flakes)]

    def step(self):
        for flake in self.flakes:
            flake[0] += 1
            if flake[0] >= HEIGHT:
                flake[0] = 0
                flake[1] = random.randrange(WIDTH)

    def covers(self, row, col):
        return [row, col] in self.flakes


def rgb(color):
    """Pad an (r, g, b) color with white=0 for RGBW strips."""
    return color + (0,) if LED_BPP == 4 else color


def draw(pixels, image, offset=0, snow=None):
    """Show the WIDTH-wide window of image starting at column offset.

    The image wraps around, so any offset works and the picture can be wider
    than the grid.
    """
    image_width = len(image[0])
    for row in range(HEIGHT):
        for col in range(WIDTH):
            led = LAYOUT[row][col]
            if led is None:
                continue
            ch = image[row][(col + offset) % image_width]
            if ch == '*':
                color = random.choice(LIGHT_COLORS)
            elif ch == '.' and snow and snow.covers(row, col):
                color = SNOW
            else:
                color = PALETTE[ch]
            pixels[led] = rgb(color)
    pixels.show()


def hold(pixels, image, seconds=3, wait_ms=400, snow=None):
    """Show image standing still, letting the lights twinkle and snow fall."""
    for _ in range(int(seconds * 1000 / wait_ms)):
        draw(pixels, image, snow=snow)
        if snow:
            snow.step()
        time.sleep(wait_ms / 1000.0)


def scroll(pixels, image, wait_ms=150, gap=3, loops=1, snow=None):
    """Scroll image right-to-left across the grid.

    gap adds blank columns after the image so it fully leaves the grid
    before it comes back around.
    """
    padded = [line + '.' * gap for line in image]
    for _ in range(loops):
        for offset in range(len(padded[0])):
            draw(pixels, padded, offset, snow)
            if snow:
                snow.step()
            time.sleep(wait_ms / 1000.0)


def make_pixels():
    return neopixel_spi.NeoPixel_SPI(board.SPI(), LED_COUNT, bpp=LED_BPP, brightness=LED_BRIGHTNESS,
                                     auto_write=False, pixel_order=LED_ORDER, bit0=LED_BIT0)


def clear(pixels):
    pixels.fill(rgb((0, 0, 0)))
    pixels.show()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('-c', '--clear', action='store_true', help='clear the display on exit')
    parser.add_argument('-s', '--snow', action='store_true', help='add falling snow to the background')
    parser.add_argument('--ho', action='store_true', help='scroll "HO HO HO!" instead of the tree')
    args = parser.parse_args()

    pixels = make_pixels()
    snow = Snowfall() if args.snow else None

    print('Press Ctrl-C to quit.')
    try:
        while args.ho:
            scroll(pixels, ['.' * WIDTH + line for line in HOHOHO], gap=0, snow=snow)
        while True:
            hold(pixels, TREE, snow=snow)       # Show the tree standing still...
            scroll(pixels, TREE, snow=snow)     # ...then scroll it off and back on.
    except KeyboardInterrupt:
        if args.clear:
            clear(pixels)
