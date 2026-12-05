# -*- coding: utf-8 -*-
"""pibooth plugin: plays the NeoPixel Christmas tree while the booth is idle.

The animation runs on the wait screen and switches off as soon as a guest
starts a session, so the colored lights don't tint the photos.

Enable it in ~/.config/pibooth/pibooth.cfg:

    [GENERAL]
    plugins = "/home/pi/neopixel/pibooth_neopixel.py"

tree_scroll.py must be in the same folder as this file.
"""

import os
import sys
import threading

import pibooth
from pibooth.utils import LOGGER

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tree_scroll  # noqa: E402

__version__ = "1.0.0"

SECTION = 'NEOPIXEL'

_strip = None
_stop = threading.Event()
_thread = None


def _start(cfg):
    global _thread
    _stop.clear()
    snow = tree_scroll.Snowfall() if cfg.getboolean(SECTION, 'snow') else None
    _thread = threading.Thread(target=tree_scroll.run_tree, args=(_strip, snow, _stop), daemon=True)
    _thread.start()


def _stop_and_clear():
    global _thread
    if _thread:
        _stop.set()
        _thread.join()
        _thread = None
    if _strip:
        tree_scroll.clear(_strip)


@pibooth.hookimpl
def pibooth_configure(cfg):
    cfg.add_option(SECTION, 'snow', False,
                   "Add falling snow behind the tree",
                   "Falling snow", ['True', 'False'])
    cfg.add_option(SECTION, 'brightness', 128,
                   "LED brightness, from 0 (off) to 255 (brightest)",
                   "Brightness", [str(i) for i in range(0, 256, 32)] + ['255'])


@pibooth.hookimpl
def pibooth_startup(cfg):
    global _strip
    try:
        _strip = tree_scroll.make_strip(cfg.getint(SECTION, 'brightness'))
    except Exception as ex:  # Usually: not running as root, or wrong pin
        LOGGER.error("NeoPixel strip could not start, animation disabled: %s", ex)


@pibooth.hookimpl
def state_wait_enter(cfg):
    if _strip:
        _start(cfg)


@pibooth.hookimpl
def state_wait_exit():
    _stop_and_clear()


@pibooth.hookimpl
def pibooth_cleanup():
    _stop_and_clear()
