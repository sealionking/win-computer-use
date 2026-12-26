# -*- coding: utf-8 -*-
"""wincu self-test.

Safe mode (default): non-destructive checks only — screen, clipboard,
window enumeration, image locate self-consistency.
--live: additionally drives a private Notepad instance (type/paste Chinese,
read text back, close). No other app is touched.
"""
import os
import sys
import tempfile
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import wincu

PASS, FAIL = 0, 0


def check(name, fn):
    global PASS, FAIL
    try:
        detail = fn()
        PASS += 1
        print(f"  [PASS] {name}" + (f" — {detail}" if detail else ""))
    except Exception as e:
        FAIL += 1
        print(f"  [FAIL] {name} — {e!r}")


def t_screen():
    w, h = wincu.get_screen_size()
    assert w > 0 and h > 0, "bad screen size"
    img = wincu.screenshot()
    assert img.width == w, f"screenshot width {img.width} != screen width {w}"
    fd, path = tempfile.mkstemp(suffix=".png")
    os.close(fd)
    wincu.screenshot(path=path)
    assert os.path.getsize(path) > 10_000, "screenshot file too small"
    os.remove(path)
    return f"{w}x{h}"


def t_locate():
    fd, path = tempfile.mkstemp(suffix=".png")
    os.close(fd)
    wincu.screenshot(path=path, region=(0, 0, 300, 200))
    hit = wincu.locate_image(path, region=(0, 0, 400, 300))
    os.remove(path)
    assert hit, "template from own screenshot not found"
    x, y = hit
    assert 0 <= x < 400 and 0 <= y < 300, "locate outside region"
    return f"found at ({x},{y})"


def t_clipboard():
    for s in ("hello wincu", "你好世界 computer-use ①", "multi\nline\ntext"):
        wincu.set_clipboard(s)
        got = wincu.get_clipboard()
        assert got == s, f"clipboard roundtrip failed: {got!r}"
    return "unicode roundtrip ok"


def t_windows():
    wins = wincu.list_windows()
    assert len(wins) > 3, f"only {len(wins)} windows"
    titles = [w["title"] for w in wins][:5]
    act = wincu.active_window()
    assert act and act["title"], "no active window"
    return f"{len(wins)} windows, active={act['title'][:30]!r}, e.g. {titles[:2]}"


def t_find_window():
    wins = wincu.list_windows()
    target = wins[0]["title"][:6]
    h = wincu.find_window(title_contains=target)
    assert h == wins[0]["handle"] or wincu.find_window(title_contains=wins[0]["title"])
    rect = wincu.get_window_rect(h)
    assert rect[2] > 0 and rect[3] > 0, "bad rect"
    return f"rect={rect}"


def t_mouse_safe():
    x, y = wincu.position()
    w, h = wincu.get_screen_size()
    wincu.move_to(min(x + 1, w - 1), min(y + 1, h - 1), duration=0.1)
    wincu.move_to(x, y, duration=0.1)
    assert wincu.position() == (x, y), "mouse did not return"
    return f"moved and restored ({x},{y})"


def live_notepad():
    import subprocess
    print("\n-- live mode: driving a private Notepad --")
    # Win11 Notepad is single-instance UWP: our Popen PID may never own a
    # window, so detect the NEW window by diffing the window set.
    before = {w["handle"] for w in wincu.list_windows()}
    subprocess.Popen(["notepad.exe"])
    h, title = None, None
    deadline = time.time() + 8
    while time.time() < deadline and h is None:
        time.sleep(0.4)
        for w in wincu.list_windows():
            if w["handle"] not in before and w["class_name"] == "Notepad":
                h, title = w["handle"], w["title"]
                break
    try:
        assert h, "no new Notepad window appeared"
        assert wincu.focus_window(h), "focus failed"
        time.sleep(0.4)
        # IME-safe input: everything through the clipboard (this machine has a
        # Chinese IME active — raw key typing gets composed/transformed)
        wincu.paste_text("ASCII typing works. 中文粘贴通道正常。", restore_clipboard=False)
        time.sleep(0.6)
        text = " ".join(c["name"] for c in wincu.dump_control_tree(title_contains=title))
        assert "ASCII" in text and "中文" in text, f"notepad text mismatch: {text[:120]!r}"
        print(f"  [PASS] notepad text read back: {text[:60]!r}")
    finally:
        if h:
            wincu.close_window(h)


def main():
    print(f"wincu {wincu.__version__} self-test (safe mode)")
    check("screen size + screenshot", t_screen)
    check("image locate self-consistency", t_locate)
    check("clipboard unicode roundtrip", t_clipboard)
    check("window enumeration + active", t_windows)
    check("find_window + rect", t_find_window)
    check("mouse move safe", t_mouse_safe)
    if "--live" in sys.argv:
        live_notepad()
    print(f"\nresult: {PASS} passed, {FAIL} failed")
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
