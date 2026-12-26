"""Screen capture and image location (physical-pixel aware)."""
import ctypes

try:  # make coordinates physical pixels under DPI scaling (best effort)
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    pass

import pyautogui
from PIL import ImageGrab

pyautogui.FAILSAFE = True  # mouse to top-left corner aborts any action


def screenshot(path=None, region=None):
    """Capture the screen.

    Args:
        path: save to this file; None returns a PIL.Image.
        region: (x, y, width, height) in physical pixels; None = full screen.
    """
    box = None
    if region:
        x, y, w, h = region
        box = (x, y, x + w, y + h)
    img = ImageGrab.grab(bbox=box, all_screens=True)
    if path:
        img.save(path)
        return path
    return img


def get_screen_size():
    """Primary screen size as (width, height) in physical pixels."""
    return pyautogui.size()


def locate_image(template, region=None, confidence=0.9, grayscale=False):
    """Find `template` on screen, return center (x, y) or None.

    Args:
        template: image path or PIL.Image.
        region: (x, y, width, height) to restrict the search.
        confidence: 0..1 fuzzy match; requires opencv-python (falls back to
            exact match without it).
    """
    try:
        import cv2  # noqa: F401
        has_cv = True
    except ImportError:
        has_cv = False
    kwargs = {"region": region, "grayscale": grayscale}
    if has_cv:
        kwargs["confidence"] = confidence
    hit = pyautogui.locateCenterOnScreen(template, **kwargs)
    return (hit.x, hit.y) if hit else None


def locate_all_images(template, region=None, confidence=0.9, limit=20):
    """Find all occurrences of `template`; return list of (x, y) centers."""
    try:
        import cv2  # noqa: F401
        has_cv = True
    except ImportError:
        has_cv = False
    kwargs = {"region": region}
    if has_cv:
        kwargs["confidence"] = confidence
    hits = list(pyautogui.locateAllOnScreen(template, **kwargs))[:limit]
    return [(h.center.x, h.center.y) for h in hits]
