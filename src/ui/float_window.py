import tkinter as tk
from datetime import datetime
import ctypes
import os

from PIL import Image, ImageTk

from src.database import get_all_items, toggle_pin, delete_item
from src.image_store import get_thumbnail_path, delete_image
from src.config import load_config, save_config
from src.ui.theme import *


def _try_set_round_corners(hwnd):
    """通过 DWM API 设置 Windows 11 圆角窗口"""
    try:
        dwmapi = ctypes.windll.dwmapi
        value = 2
        dwmapi.DwmSetWindowAttribute(
            hwnd, 33, ctypes.byref(ctypes.c_int(value)), ctypes.sizeof(ctypes.c_int)
        )
    except Exception:
        pass


class FloatWindow:
    """桌面悬浮窗 — Windows 11 风格，圆角半透明，始终置顶"""

    def __init__(self, parent_root, on_show_main=None):
        self.parent_root = parent_root
        self.on_show_main = on_show_main
        self._visible = False
        self._hide_timer_id = None
        self._drag_data = {"x": 0, "y": 0}
        self._pin_mode = False
        self._dots_visible = False
        self._item_rows = []
        self._cached_count = -1
        self._cached_first_id = None

        self.window = tk.Toplevel(parent_root)
        self.window.withdraw()
        self.window.overrideredirect(True)
        self.window.attributes("-topmost", True)
        self.window.attributes("-alpha", FLOAT_ALPHA)
        self.window.configure(bg=FLOAT_BG)

        self._load_position()
        self.window.geometry(
            f"{FLOAT_WIDTH}x{FLOAT_HEIGHT}+{self._pos_x}+{self._pos_y}"
        )

        self.window.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(self.window.winfo_id())
        _try_set_round_corners(hwnd)

        self._build_ui()
        self._bind_events()

    def _load_position(self):
        config = load_config()
        screen_w = self.parent_root.winfo_screenwidth()
        screen_h = self.parent_root.winfo_screenheight()
        self._pos_x = config.get("float_pos_x") or (screen_w - FLOAT_WIDTH - 40)
        self._pos_y = config.get("float_pos_y") or (screen_h - FLOAT_HEIGHT - 60)

    def _save_position(self):
        x = self.window.winfo_x()
        y = self.window.winfo_y()
        config = load_config()
        config["float_pos_x"] = x
        config["float_pos_y"] = y
        save_config(config)

    def _build_ui(self):
        self._build_header()
        self._build_item_list()
        self._build_footer()

    def _build_header(self):
        header = tk.Frame(self.window, bg=FLOAT_HEADER_BG, height=FLOAT_HEADER_HEIGHT)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        title = tk.Label(
            header,
            text="  \U0001F4CB 最近记录",
            font=(FONT_FAMILY, 10, "bold"),
            fg=COLOR_TEXT_PRIMARY,
            bg=FLOAT_HEADER_BG,
        )
        title.pack(side=tk.LEFT, padx=(10, 0))
        title.bind("<Button-1>", self._start_drag)
        title.bind("<B1-Motion>", self._do_drag)
        title.bind("<ButtonRelease-1>", self._stop_drag)

        self.dots_container = tk.Frame(header, bg=FLOAT_HEADER_BG)
        self.dots_container.pack(side=tk.RIGHT, padx=(0, 6))

        self.dots_label = tk.Label(
            self.dots_container,
            text="\u22EF",
            font=("Segoe UI", 14),
            fg=COLOR_TEXT_SECONDARY,
            bg=FLOAT_HEADER_BG,
            cursor="hand2",
        )
        self.dots_label.pack(side=tk.RIGHT)

        self.dots_menu_frame = tk.Frame(self.dots_container, bg=FLOAT_HEADER_BG)

        self.btn_pin_dots = tk.Label(
            self.dots_menu_frame,
            text="\U0001F4CC",
            font=("Segoe UI Emoji", 11),
            fg=COLOR_TEXT_SECONDARY,
            bg=FLOAT_HEADER_BG,
            cursor="hand2",
        )
        self.btn_pin_dots.pack(side=tk.LEFT, padx=(0, 2))

        self.btn_close_dots = tk.Label(
            self.dots_menu_frame,
            text="\u274C",
            font=("Segoe UI Emoji", 9),
            fg=COLOR_TEXT_SECONDARY,
            bg=FLOAT_HEADER_BG,
            cursor="hand2",
        )
        self.btn_close_dots.pack(side=tk.LEFT, padx=(2, 0))

        self.dots_label.bind("<Enter>", self._show_dots_menu)
        self.dots_label.bind("<Button-1>", self._show_dots_menu)
        self.btn_pin_dots.bind("<Button-1>", self._toggle_pin_mode)
        self.btn_close_dots.bind("<Button-1>", lambda e: self.hide())

        btn_hide = tk.Label(
            header,
            text="\u2014",
            font=("Segoe UI", 10),
            fg=COLOR_TEXT_SECONDARY,
            bg=FLOAT_HEADER_BG,
            cursor="hand2",
        )
        btn_hide.pack(side=tk.RIGHT, padx=(0, 4))
        btn_hide.bind("<Button-1>", lambda e: self.hide())

        self.header = header
        header.bind("<Button-1>", self._start_drag)
        header.bind("<B1-Motion>", self._do_drag)
        header.bind("<ButtonRelease-1>", self._stop_drag)

    def _show_dots_menu(self, event=None):
        if self._dots_visible:
            return
        self._dots_visible = True
        self.dots_label.pack_forget()
        self.dots_menu_frame.pack(side=tk.RIGHT)

    def _hide_dots_menu(self):
        if not self._dots_visible:
            return
        self._dots_visible = False
        self.dots_menu_frame.pack_forget()
        self.dots_label.pack(side=tk.RIGHT)

    def _toggle_pin_mode(self, event=None):
        self._pin_mode = not self._pin_mode
        self._hide_dots_menu()
        if self._pin_mode:
            self._cancel_auto_hide()
            pin_color = COLOR_PIN
        else:
            self._start_auto_hide()
            pin_color = COLOR_TEXT_SECONDARY
        self.btn_pin_dots.configure(fg=pin_color)

    def _build_item_list(self):
        container = tk.Frame(self.window, bg=FLOAT_BG)
        container.pack(fill=tk.BOTH, expand=True)

        self.list_canvas = tk.Canvas(
            container,
            bg=FLOAT_BG,
            highlightthickness=0,
            bd=0,
        )
        scrollbar = tk.Frame(container, width=4, bg=FLOAT_BG)

        self.items_frame = tk.Frame(self.list_canvas, bg=FLOAT_BG)
        self.items_frame.bind(
            "<Configure>",
            lambda e: self.list_canvas.configure(
                scrollregion=self.list_canvas.bbox("all")
            ),
        )

        self.list_canvas_window = self.list_canvas.create_window(
            (0, 4), window=self.items_frame, anchor="nw"
        )
        self.list_canvas.configure(yscrollcommand=lambda *a: None)

        self.list_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.list_canvas.bind("<Enter>", lambda e: self._cancel_auto_hide())
        self.list_canvas.bind("<Leave>", lambda e: self._start_auto_hide())
        self.list_canvas.bind("<Configure>", self._on_list_resize)

    def _on_list_resize(self, event):
        if event.widget == self.list_canvas:
            width = event.width - 8
            if width > 50:
                self.list_canvas.itemconfig(self.list_canvas_window, width=width)

    def _build_footer(self):
        footer = tk.Frame(self.window, bg=FLOAT_HEADER_BG, height=FLOAT_FOOTER_HEIGHT)
        footer.pack(fill=tk.X, side=tk.BOTTOM)
        footer.pack_propagate(False)

        link = tk.Label(
            footer,
            text="  \u67E5\u770B\u5168\u90E8 \u2192",
            font=(FONT_FAMILY, 9),
            fg=COLOR_PRIMARY,
            bg=FLOAT_HEADER_BG,
            cursor="hand2",
        )
        link.pack(side=tk.RIGHT, padx=(0, 10))
        link.bind("<Button-1>", lambda e: self._on_open_main())
        link.bind("<Enter>", lambda e: link.configure(fg=COLOR_PRIMARY_DARK))
        link.bind("<Leave>", lambda e: link.configure(fg=COLOR_PRIMARY))

    def _bind_events(self):
        self.window.bind("<Enter>", lambda e: self._cancel_auto_hide())
        self.window.bind("<Leave>", lambda e: self._start_auto_hide())
        self.window.bind("<Escape>", lambda e: self.hide())

    def _start_drag(self, event):
        self._drag_data["x"] = event.x
        self._drag_data["y"] = event.y
        self._cancel_auto_hide()

    def _do_drag(self, event):
        x = self.window.winfo_x() + event.x - self._drag_data["x"]
        y = self.window.winfo_y() + event.y - self._drag_data["y"]
        self.window.geometry(f"+{x}+{y}")

    def _stop_drag(self, event):
        self._save_position()
        if not self._pin_mode:
            self._start_auto_hide()

    def _start_auto_hide(self):
        if self._pin_mode:
            return
        self._cancel_auto_hide()
        self._hide_timer_id = self.window.after(FLOAT_AUTO_HIDE_MS, self.hide)

    def _cancel_auto_hide(self):
        if self._hide_timer_id:
            self.window.after_cancel(self._hide_timer_id)
            self._hide_timer_id = None

    def show(self):
        if self._visible:
            return
        self._visible = True
        self.window.deiconify()
        self.window.lift()
        self.window.focus_force()
        self._refresh(force=True)
        if not self._pin_mode:
            self._start_auto_hide()

    def hide(self):
        if not self._visible:
            return
        self._visible = False
        self._cancel_auto_hide()
        self._hide_dots_menu()
        self.window.withdraw()

    def toggle(self):
        if self._visible:
            self.hide()
        else:
            self.show()

    def is_visible(self):
        return self._visible

    def _refresh(self, force=False):
        items = get_all_items(limit=FLOAT_MAX_ITEMS)

        if not force:
            new_count = len(items)
            new_first_id = items[0]["id"] if items else None
            if new_count == self._cached_count and new_first_id == self._cached_first_id:
                return

        self._cached_count = len(items)
        self._cached_first_id = items[0]["id"] if items else None
        self._item_rows.clear()
        for widget in self.items_frame.winfo_children():
            widget.destroy()

        if not items:
            frame = tk.Frame(self.items_frame, bg=FLOAT_BG)
            frame.pack(expand=True, fill=tk.BOTH, pady=30)
            tk.Label(
                frame,
                text="\u6682\u65E0\u8BB0\u5F55",
                font=(FONT_FAMILY, 10),
                fg=COLOR_TEXT_SECONDARY,
                bg=FLOAT_BG,
            ).pack()
            return

        for item in items:
            self._create_item_row(item)

    def _create_item_row(self, item):
        outer = tk.Frame(self.items_frame, bg=FLOAT_BG)
        outer.pack(fill=tk.X, padx=6, pady=(0, 4))

        row = tk.Frame(outer, bg=FLOAT_BG, cursor="hand2")
        row.pack(fill=tk.X, padx=0, pady=0)
        row.columnconfigure(0, weight=1)

        if item["content_type"] == "text":
            text = item["content_text"] or ""
            if len(text) > 60:
                text = text[:60] + "..."
            label = tk.Label(
                row,
                text=text,
                font=(FONT_FAMILY, 9),
                fg=COLOR_TEXT_PRIMARY,
                bg=FLOAT_BG,
                wraplength=FLOAT_WIDTH - 70,
                justify="left",
                anchor="w",
            )
            label.grid(row=0, column=0, sticky="w", padx=(8, 4), pady=(4, 0))

        else:
            icon_frame = tk.Frame(row, bg=FLOAT_BG)
            icon_frame.grid(row=0, column=0, sticky="w", padx=(8, 4), pady=(4, 0))

            thumb_path = get_thumbnail_path(item["image_path"])
            if thumb_path and os.path.exists(thumb_path):
                try:
                    img = Image.open(thumb_path)
                    img.thumbnail((40, 40))
                    photo = ImageTk.PhotoImage(img)
                    img_label = tk.Label(icon_frame, image=photo, bg=FLOAT_BG)
                    img_label.image = photo
                    img_label.pack(side=tk.LEFT)
                except Exception:
                    pass
            tk.Label(
                icon_frame,
                text="[\u56FE\u7247]",
                font=(FONT_FAMILY, 9),
                fg=COLOR_TEXT_SECONDARY,
                bg=FLOAT_BG,
            ).pack(side=tk.LEFT, padx=(4, 0))

        time_label = tk.Label(
            row,
            text=_format_float_time(item["created_at"]),
            font=(FONT_FAMILY, 8),
            fg=COLOR_TEXT_SECONDARY,
            bg=FLOAT_BG,
        )
        time_label.grid(row=1, column=0, sticky="w", padx=(8, 4), pady=(0, 4))

        pin_btn = tk.Label(
            row,
            text="\U0001F4CC" if item["is_pinned"] else "",
            font=("Segoe UI Emoji", 9),
            fg=COLOR_PIN if item["is_pinned"] else FLOAT_BG,
            bg=FLOAT_BG,
            cursor="hand2",
        )
        pin_btn.grid(row=0, column=1, rowspan=2, sticky="ne", padx=(0, 4), pady=(4, 0))
        pin_btn.bind("<Button-1>", lambda e, i=item: self._on_toggle_pin(i))

        row.bind("<Button-1>", lambda e, i=item: self._on_item_click(i))
        row.bind(
            "<Double-Button-1>", lambda e, i=item: self._on_item_double_click(i)
        )
        row.bind(
            "<Enter>", lambda e, r=row, p=pin_btn, i=item: self._on_row_enter(r, p, i)
        )
        row.bind(
            "<Leave>", lambda e, i=item, r=row, p=pin_btn: self._on_row_leave(r, p, i)
        )

        for child in row.winfo_children():
            child.bind("<Button-1>", lambda e, i=item: self._on_item_click(i))
            child.bind(
                "<Double-Button-1>", lambda e, i=item: self._on_item_double_click(i)
            )

        self._item_rows.append((row, pin_btn, item))

    def _on_row_enter(self, row, pin_btn, item):
        row.configure(bg=FLOAT_ITEM_HOVER)
        for child in row.winfo_children():
            try:
                child.configure(bg=FLOAT_ITEM_HOVER)
            except Exception:
                pass
        if not item["is_pinned"]:
            pin_btn.configure(text="\U0001F4CC", fg=COLOR_TEXT_SECONDARY)

    def _on_row_leave(self, row, pin_btn, item):
        row.configure(bg=FLOAT_BG)
        for child in row.winfo_children():
            try:
                child.configure(bg=FLOAT_BG)
            except Exception:
                pass
        if item["is_pinned"]:
            pin_btn.configure(text="\U0001F4CC", fg=COLOR_PIN)
        else:
            pin_btn.configure(text="", fg=FLOAT_BG)

    def _on_item_click(self, item):
        self._copy_item(item)

    def _on_item_double_click(self, item):
        self._copy_item(item)
        if not self._pin_mode:
            self.window.after(200, self.hide)

    def _on_toggle_pin(self, item):
        toggle_pin(item["id"])
        self._refresh(force=True)

    def _copy_item(self, item):
        from src.clipboard_listener import ClipboardListener
        ClipboardListener.skip_next = True
        if item["content_type"] == "text":
            import pyperclip
            pyperclip.copy(item["content_text"] or "")
        else:
            from src.ui.card_frame import _set_clipboard_image
            if item["image_path"] and os.path.exists(item["image_path"]):
                try:
                    _set_clipboard_image(item["image_path"])
                except Exception:
                    pass
        self._show_toast()

    def _show_toast(self):
        try:
            toast = tk.Toplevel(self.window)
            toast.overrideredirect(True)
            toast.attributes("-topmost", True)
            toast.configure(bg=COLOR_TOAST_BG)
            tk.Label(
                toast,
                text="\u2713 \u5DF2\u590D\u5236",
                font=(FONT_FAMILY, 9),
                fg=COLOR_TOAST_TEXT,
                bg=COLOR_TOAST_BG,
                padx=14,
                pady=6,
            ).pack()
            x = self.window.winfo_x() + (FLOAT_WIDTH - 80) // 2
            y = self.window.winfo_y() + FLOAT_HEIGHT // 2 - 15
            toast.geometry(f"+{x}+{y}")
            toast.after(800, toast.destroy)
        except Exception:
            pass

    def _on_open_main(self):
        self.hide()
        if self.on_show_main:
            self.on_show_main()

    def refresh(self):
        if self._visible:
            self._refresh(force=False)


def _format_float_time(time_str):
    try:
        dt = datetime.strptime(time_str, "%Y-%m-%d %H:%M:%S")
    except Exception:
        return time_str
    now = datetime.now()
    diff = now - dt
    if diff.days == 0:
        if diff.seconds < 60:
            return "刚刚"
        if diff.seconds < 3600:
            return f"{diff.seconds // 60}分钟前"
        return f"{diff.seconds // 3600}小时前"
    elif diff.days == 1:
        return "昨天"
    elif diff.days < 7:
        return f"{diff.days}天前"
    else:
        return dt.strftime("%m-%d")
