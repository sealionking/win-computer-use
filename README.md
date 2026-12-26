# wincu — Windows Computer Use Toolkit

一个轻量的 Windows 桌面自动化工具集：截图、找图、鼠标、键盘（含中文输入）、窗口管理、UIA 控件树。为 AI Agent 的 "computer use" 场景设计，也可作为普通 Python 库使用。

## 安装

```bash
pip install -r requirements.txt
```

## 快速上手

```python
import wincu

img = wincu.screenshot()                    # 截图（返回 PIL.Image）
w, h = wincu.get_screen_size()              # 屏幕尺寸

wincu.click(800, 600)                       # 移动并左键点击
wincu.drag(100, 100, 400, 400)              # 拖拽
wincu.scroll(-3)                            # 滚轮

wincu.write("hello")                        # ASCII 打字
wincu.paste_text("你好，世界")               # 中文输入（剪贴板通道，可靠）
wincu.hotkey("ctrl", "s")                   # 组合键

wincu.list_windows()                        # 枚举可见窗口
h = wincu.find_window(title_contains="微信")
wincu.focus_window(h)                       # 前置窗口
wincu.close_window(h)                       # 温和关闭（WM_CLOSE）

wincu.locate_image("button.png")             # 屏幕找图 → (x, y) 或 None

tree = wincu.dump_control_tree("记事本")      # UIA 控件树
wincu.click_control("记事本", control_name="文件")   # 点击控件
wincu.control_text("记事本")                  # 读取控件文本
```

## API 一览

| 模块 | 能力 |
|---|---|
| `screen` | `screenshot` / `get_screen_size` / `locate_image` / `locate_all_images` |
| `mouse` | `position` / `move_to` / `click` / `double_click` / `right_click` / `middle_click` / `drag` / `scroll` / `mouse_down` / `mouse_up` |
| `keyboard` | `write` / `type_text` / `paste_text` / `press` / `hotkey` / `key_down` / `key_up` / `set_clipboard` / `get_clipboard` |
| `window` | `list_windows` / `find_window` / `active_window` / `focus_window` / `get_window_rect` / `move_window` / `close_window` / `minimize_window` / `maximize_window` / `restore_window` |
| `ui` | `dump_control_tree` / `find_control` / `click_control` / `control_text`（基于 UIA，适合原生应用） |

## 中文输入说明

Windows 下没有可靠的 IME 无关 Unicode 按键注入，所以：

- **ASCII**：`write()` 直接键击；
- **中文/任意 Unicode**：`paste_text()` 走剪贴板 + Ctrl+V（自动保存并恢复原剪贴板内容），这是生产级方案。

## 输入法说明（重要）

本机若挂着中文输入法（拼音/五笔等 IME），**raw 键击会被 IME 截获**：字母进组词框、空格被吃掉选字（实测 `a + space` 落地成"啊"）。因此：

- **推荐**：任何文本（包括纯英文）一律 `paste_text()` 走剪贴板，IME 无法干扰；
- `write()` 仅用于无 IME 干扰的场景、或快捷键序列（`press`/`hotkey` 不受影响）；
- 需要打字前可切英文键盘布局（`hotkey('win', 'space')`）再 `write()`。

## 安全设计

- pyautogui **FAILSAFE 默认开启**：把鼠标甩到屏幕左上角可紧急中止任何自动化动作。
- `close_window` 发送 `WM_CLOSE`（温和关闭，给应用自己保存的机会），不是强杀进程。
- `locate_image` 的模糊匹配需要 `opencv-python`（未装时自动退化为精确匹配）。
- 高 DPI 屏幕下坐标统一使用物理像素（导入时自动声明 DPI awareness）。

## 自测

```bash
python tests/selftest.py           # 安全模式（不动任何应用）
python tests/selftest.py --live    # 追加：驱动一个私有记事本验证真实输入
```

## 适用边界

- 原生 Win32 / WinForm / Qt / WPF 应用：全部能力可用。
- Chromium/Electron（Chrome、VS Code、桌面微信）：截图+鼠标键盘可用；DOM 级操作请用 CDP（如 chrome-devtools-mcp），别用 UIA。

## License

MIT
