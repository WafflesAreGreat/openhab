#!/usr/bin/env python3
# Checks the strip settings and the LED numbering.
#
#   python3 led_test.py                       # RGB, 3 bytes per LED (this grid)
#   python3 led_test.py --bpp 4 --order RGBW  # RGBW, 4 bytes per LED
#
# Step 1 turns every LED red. If you see a mix of colors, the bpp/order
# settings are wrong for this strip: try another combination.
# Step 2 lights one LED at a time. Press Enter to move to the next one and
# check it matches the number in the spreadsheet.
# Stop pibooth first: only one program can drive the LEDs at a time.

import argparse

import board
import neopixel_spi

parser = argparse.ArgumentParser()
parser.add_argument('--count', type=int, default=50)
parser.add_argument('--bpp', type=int, default=3, choices=[3, 4])
parser.add_argument('--order', default='RGB', help='RGB, GRB, RGBW, GRBW, ...')
parser.add_argument('--brightness', type=float, default=0.2)
args = parser.parse_args()

pixels = neopixel_spi.NeoPixel_SPI(board.SPI(), args.count, bpp=args.bpp, brightness=args.brightness,
                                   auto_write=False, pixel_order=getattr(neopixel_spi, args.order),
                                   bit0=0b10000000)


def color(r, g, b):
    return (r, g, b, 0) if args.bpp == 4 else (r, g, b)


try:
    pixels.fill(color(255, 0, 0))
    pixels.show()
    input('Step 1: every LED should be red. Press Enter to continue...')

    for i in range(args.count):
        pixels.fill(color(0, 0, 0))
        pixels[i] = color(255, 255, 255)
        pixels.show()
        input('Step 2: LED %d is lit. Press Enter for the next one...' % i)
except KeyboardInterrupt:
    pass
finally:
    pixels.fill(color(0, 0, 0))
    pixels.show()
