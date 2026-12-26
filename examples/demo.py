# -*- coding: utf-8 -*-
"""wincu demo — 30 秒看懂全部能力。"""
import time
import wincu

# 1. 屏幕
img = wincu.screenshot()               # PIL.Image, 或 screenshot(path="shot.png")
print("屏幕尺寸:", wincu.get_screen_size())

# 2. 找图（返回屏幕坐标中心，找不到返回 None）
# hit = wincu.locate_image("button.png", confidence=0.9)

# 3. 鼠标
wincu.move_to(500, 400)
wincu.click(500, 400)                  # 移动并左键点
wincu.right_click()                    # 原地右键
wincu.scroll(-3)                       # 向下滚 3 格
print("鼠标位置:", wincu.position())

# 4. 键盘（ASCII 直接打；中文走剪贴板粘贴，可靠）
wincu.press("enter")
wincu.hotkey("ctrl", "a")
wincu.write("hello")                   # ASCII
wincu.paste_text("你好，世界")          # 中文/Unicode

# 5. 窗口
for w in wincu.list_windows():
    print(w["title"][:40], w["class_name"], w["rect"])
# h = wincu.find_window(title_contains="微信")
# wincu.focus_window(h); wincu.maximize_window(h); wincu.close_window(h)

# 6. UIA 元素（原生应用"看得见"的控件）
# tree = wincu.dump_control_tree("记事本")
# wincu.click_control("记事本", control_name="文件")   # 点菜单
# print(wincu.control_text("记事本"))                  # 读文本框

time.sleep(0.2)
