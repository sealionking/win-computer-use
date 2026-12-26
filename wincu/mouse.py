"""Mouse control (pyautogui backend, failsafe enabled)."""
import pyautogui

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.05


def position():
    """Current mouse position as (x, y)."""
    return pyautogui.position()


def move_to(x, y, duration=0.25):
    """Move the cursor to (x, y)."""
    pyautogui.moveTo(x, y, duration=duration)


def click(x=None, y=None, button="left", clicks=1, interval=0.05):
    """Click; if x/y given, move there first. button: left|right|middle."""
    pyautogui.click(x=x, y=y, button=button, clicks=clicks, interval=interval)


def double_click(x=None, y=None):
    """Double click (left)."""
    pyautogui.doubleClick(x=x, y=y)


def right_click(x=None, y=None):
    """Right click; if x/y given, move there first."""
    pyautogui.click(x=x, y=y, button="right")


def middle_click(x=None, y=None):
    """Middle click."""
    pyautogui.click(x=x, y=y, button="middle")


def drag(x1, y1, x2, y2, duration=0.5, button="left"):
    """Press at (x1, y1), drag to (x2, y2), release."""
    pyautogui.moveTo(x1, y1, duration=duration / 3)
    pyautogui.mouseDown(button=button)
    try:
        pyautogui.moveTo(x2, y2, duration=duration)
    finally:
        pyautogui.mouseUp(button=button)


def scroll(amount):
    """Scroll wheel; positive = up, negative = down."""
    pyautogui.scroll(amount)


def mouse_down(button="left"):
    """Hold a mouse button down (pair with mouse_up)."""
    pyautogui.mouseDown(button=button)


def mouse_up(button="left"):
    """Release a mouse button."""
    pyautogui.mouseUp(button=button)
