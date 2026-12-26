"""Keyboard input + clipboard.

Windows typing has two paths:
- ASCII text -> pyautogui key events (write/type_text).
- CJK / unicode text -> clipboard + Ctrl+V (paste_text), the reliable way,
  since Windows has no useful IME-independent unicode key events.
"""
import ctypes
import time

import pyautogui

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.02

CF_UNICODETEXT = 13
GMEM_MOVEABLE = 0x0002


def _user32():
    u = ctypes.WinDLL("user32", use_last_error=True)
    u.SetClipboardData.restype = ctypes.c_void_p
    u.SetClipboardData.argtypes = [ctypes.c_uint, ctypes.c_void_p]
    u.GetClipboardData.restype = ctypes.c_void_p
    return u


def _kernel32():
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.GlobalAlloc.restype = ctypes.c_void_p
    k.GlobalAlloc.argtypes = [ctypes.c_uint, ctypes.c_size_t]
    k.GlobalLock.restype = ctypes.c_void_p
    k.GlobalLock.argtypes = [ctypes.c_void_p]
    k.GlobalUnlock.argtypes = [ctypes.c_void_p]
    k.GlobalFree.argtypes = [ctypes.c_void_p]
    return k


def set_clipboard(text):
    """Put unicode text on the clipboard."""
    data = str(text)
    user32 = _user32()
    kernel32 = _kernel32()
    user32.OpenClipboard(None)
    try:
        user32.EmptyClipboard()
        nbytes = (len(data) + 1) * ctypes.sizeof(ctypes.c_wchar)
        h = kernel32.GlobalAlloc(GMEM_MOVEABLE, nbytes)
        if not h:
            raise OSError("GlobalAlloc failed")
        p = kernel32.GlobalLock(h)
        try:
            ctypes.memmove(p, ctypes.create_unicode_buffer(data), nbytes)
        finally:
            kernel32.GlobalUnlock(h)
        if not user32.SetClipboardData(CF_UNICODETEXT, h):
            kernel32.GlobalFree(h)
            raise OSError("SetClipboardData failed")
    finally:
        user32.CloseClipboard()


def get_clipboard():
    """Read unicode text from the clipboard (or '')."""
    user32 = _user32()
    kernel32 = _kernel32()
    if not user32.IsClipboardFormatAvailable(CF_UNICODETEXT):
        return ""
    user32.OpenClipboard(None)
    try:
        h = user32.GetClipboardData(CF_UNICODETEXT)
        if not h:
            return ""
        p = kernel32.GlobalLock(h)
        try:
            return ctypes.c_wchar_p(p).value or ""
        finally:
            kernel32.GlobalUnlock(h)
    finally:
        user32.CloseClipboard()


def write(text, interval=0.02):
    """Type ASCII characters as key events."""
    pyautogui.write(text, interval=interval)


def type_text(text, interval=0.02):
    """Type text into the focused control. Pure-key event path; CJK characters
    cannot be typed this way — use paste_text for those."""
    pyautogui.write(text, interval=interval)


def paste_text(text, restore_clipboard=True):
    """Set clipboard to `text`, then Ctrl+V into the focused control.
    The safe way to input Chinese/unicode. Restores the previous clipboard."""
    old = get_clipboard() if restore_clipboard else None
    set_clipboard(text)
    time.sleep(0.05)
    pyautogui.hotkey("ctrl", "v")
    if restore_clipboard and old is not None:
        time.sleep(0.25)
        set_clipboard(old)


def press(key, presses=1, interval=0.05):
    """Press a single key, e.g. press('enter')."""
    pyautogui.press(key, presses=presses, interval=interval)


def hotkey(*keys):
    """Press a combination, e.g. hotkey('ctrl', 'shift', 'esc')."""
    pyautogui.hotkey(*keys)


def key_down(key):
    """Hold a key down (pair with key_up)."""
    pyautogui.keyDown(key)


def key_up(key):
    """Release a key."""
    pyautogui.keyUp(key)
