"""wincu — Windows Computer Use toolkit (screen / mouse / keyboard / window / ui)."""

__version__ = "0.1.0"

from .screen import screenshot, get_screen_size, locate_image, locate_all_images
from .mouse import (
    position, move_to, click, double_click, right_click,
    middle_click, drag, scroll, mouse_down, mouse_up,
)
from .keyboard import (
    type_text, paste_text, set_clipboard, get_clipboard,
    press, hotkey, key_down, key_up, write,
)
from .window import (
    list_windows, find_window, active_window, focus_window,
    get_window_rect, move_window, close_window, minimize_window,
    maximize_window, restore_window,
)
from .ui import dump_control_tree, find_control, click_control, control_text

__all__ = [
    "screenshot", "get_screen_size", "locate_image", "locate_all_images",
    "position", "move_to", "click", "double_click", "right_click",
    "middle_click", "drag", "scroll", "mouse_down", "mouse_up",
    "type_text", "paste_text", "set_clipboard", "get_clipboard",
    "press", "hotkey", "key_down", "key_up", "write",
    "list_windows", "find_window", "active_window", "focus_window",
    "get_window_rect", "move_window", "close_window", "minimize_window",
    "maximize_window", "restore_window",
    "dump_control_tree", "find_control", "click_control", "control_text",
]
