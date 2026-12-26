"""UI Automation layer (pywinauto): element trees, find/click controls.

Best for native Win32 / WinForm / Qt apps and apps with decent UIA support
(WeChat, Notepad, Explorer...). Chromium/Electron content needs CDP instead.
"""
from pywinauto import Desktop


def _connect(handle):
    return Application(backend="uia").connect(handle=handle)


def _match_window(title_contains=None, pid=None):
    for w in Desktop(backend="uia").windows():
        t = w.window_text() or ""
        if title_contains is not None and title_contains.lower() not in t.lower():
            continue
        if pid is not None and w.process_id() != pid:
            continue
        return w
    return None


def dump_control_tree(title_contains=None, pid=None, max_items=400):
    """Text snapshot of a window's control tree (match by title substring or pid):
    [{name, control_type, rect}, ...] (breadth-limited)."""
    w = _match_window(title_contains, pid)
    if w is None:
        return []
    out = []
    try:
        for elem in w.descendants():
            if len(out) >= max_items:
                break
            try:
                rect = elem.rectangle()
                out.append({
                    "name": (elem.window_text() or "")[:80],
                    "control_type": elem.friendly_class_name(),
                    "rect": (rect.left, rect.top, rect.width(), rect.height()),
                })
            except Exception:
                continue
    except Exception:
        pass
    return out


def find_control(title_contains=None, control_name=None, control_type=None, pid=None):
    """Find a control inside a window.
    Args:
        title_contains: window title substring (or None with pid).
        control_name: control text/name substring (None = window itself).
        control_type: e.g. 'Button', 'Edit'.
        pid: match window by process id.
    Returns a pywinauto element or None. Use element.click_input() on it."""
    w = _match_window(title_contains, pid)
    if w is None:
        return None
    if control_name is None and control_type is None:
        return w
    try:
        criteria = {}
        if control_name:
            criteria["title_re"] = ".*" + control_name + ".*"
        if control_type:
            criteria["control_type"] = control_type
        return w.child_window(**criteria)
    except Exception:
        return None


def click_control(title_contains=None, control_name=None, control_type=None, pid=None, double=False):
    """Click a control inside a window by its text/type. Returns True if clicked."""
    elem = find_control(title_contains, control_name, control_type, pid)
    if elem is None:
        return False
    try:
        if double:
            elem.double_click_input()
        else:
            elem.click_input()
        return True
    except Exception:
        return False


def control_text(title_contains=None, control_name=None, control_type=None, pid=None):
    """Read a control's text. Returns None if not found."""
    elem = find_control(title_contains, control_name, control_type, pid)
    if elem is None:
        return None
    try:
        return elem.window_text()
    except Exception:
        return None
