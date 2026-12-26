"""Window management via Win32 API."""
import ctypes
from ctypes import wintypes

user32 = ctypes.WinDLL("user32", use_last_error=True)

GW_OWNER = 4
WM_CLOSE = 0x0010
SW_MINIMIZE, SW_MAXIMIZE, SW_RESTORE = 6, 3, 9


def _callback(cb, extra):
    WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    user32.EnumWindows(WNDENUMPROC(cb), extra)


def _title(hwnd):
    n = user32.GetWindowTextLengthW(hwnd)
    buf = ctypes.create_unicode_buffer(n + 1)
    user32.GetWindowTextW(hwnd, buf, n + 1)
    return buf.value


def _class(hwnd):
    buf = ctypes.create_unicode_buffer(256)
    user32.GetClassNameW(hwnd, buf, 256)
    return buf.value


def _is_visible_window(hwnd):
    if not user32.IsWindowVisible(hwnd):
        return False
    if not _title(hwnd).strip():
        return False
    # skip tooltips owned by other windows
    if user32.GetWindow(hwnd, GW_OWNER):
        return False
    return True


def _rect_of(hwnd):
    r = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(r))
    return (r.left, r.top, r.right - r.left, r.bottom - r.top)


def list_windows():
    """All visible top-level windows: [{handle, title, class_name, pid, rect}]."""
    out = []

    def cb(hwnd, _):
        if _is_visible_window(hwnd):
            pid = wintypes.DWORD()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            out.append({
                "handle": hwnd,
                "title": _title(hwnd),
                "class_name": _class(hwnd),
                "pid": pid.value,
                "rect": _rect_of(hwnd),
            })
        return True

    _callback(cb, 0)
    return out


def find_window(title_contains=None, class_name=None):
    """First visible window matching title substring and/or class; None if absent."""
    for w in list_windows():
        if title_contains is not None and title_contains not in w["title"]:
            continue
        if class_name is not None and class_name != w["class_name"]:
            continue
        return w["handle"]
    return None


def active_window():
    """{handle, title, class_name} of the current foreground window."""
    hwnd = user32.GetForegroundWindow()
    if not hwnd:
        return None
    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    return {
        "handle": hwnd, "title": _title(hwnd), "class_name": _class(hwnd),
        "pid": pid.value, "rect": _rect_of(hwnd),
    }


def focus_window(handle):
    """Bring a window to front. Returns True on success.

    Works around the Windows foreground lock (background processes may not
    steal focus) with the standard ALT-key trick."""
    if user32.IsIconic(handle):
        user32.ShowWindow(handle, SW_RESTORE)
    if user32.SetForegroundWindow(handle):
        return True
    user32.keybd_event(0x12, 0, 0, 0)   # ALT down — releases the foreground lock
    user32.keybd_event(0x12, 0, 0x0002, 0)  # ALT up (KEYEVENTF_KEYUP)
    if user32.SetForegroundWindow(handle):
        return True
    user32.BringWindowToTop(handle)
    return bool(user32.GetForegroundWindow() == handle)


def get_window_rect(handle):
    """(x, y, width, height) of the window."""
    return _rect_of(handle)


def move_window(handle, x, y, width=None, height=None):
    """Reposition/resize a window. width/height None keeps current size."""
    rect = _rect_of(handle)
    w = width if width is not None else rect[2]
    h = height if height is not None else rect[3]
    user32.SetWindowPos(handle, 0, x, y, w, h, 0x0004)  # SWP_NOZORDER


def close_window(handle):
    """Send WM_CLOSE to a window (gentle close, not force-kill)."""
    user32.PostMessageW(handle, WM_CLOSE, 0, 0)


def minimize_window(handle):
    user32.ShowWindow(handle, SW_MINIMIZE)


def maximize_window(handle):
    user32.ShowWindow(handle, SW_MAXIMIZE)


def restore_window(handle):
    user32.ShowWindow(handle, SW_RESTORE)
