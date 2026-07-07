import tkinter as tk
from tkinter import ttk
import ttkbootstrap as ttkb

from src.database import init_database, get_all_items, search_items
from src.ui.card_frame import CardFrame
from src.ui.theme import *


class MainWindow:
    """主窗口"""

    def __init__(self):
        init_database()

        self.root = ttkb.Window(
            title="历史粘贴板",
            themename="litera",
            size=(620, 700),
            minsize=(420, 500),
        )
        # 立即隐藏窗口，防止启动时闪烁
        self.root.withdraw()
        self.root.update_idletasks()
        self.root.eval("tk::PlaceWindow . center")
        self.root.configure(bg=COLOR_BG)

        self._cached_count = -1  # 上次刷新时的数据条数
        self._build_top_bar()
        self._build_card_list()

    def _build_top_bar(self):
        """顶部栏：标题 + 搜索框 + 设置"""
        top_frame = tk.Frame(self.root, bg=COLOR_BG)
        top_frame.pack(fill=tk.X, padx=16, pady=(14, 8))

        # 标题
        title = tk.Label(
            top_frame,
            text="历史粘贴板",
            font=FONT_TITLE,
            fg=COLOR_PRIMARY,
            bg=COLOR_BG,
        )
        title.pack(side=tk.LEFT)

        # 设置按钮
        btn_settings = tk.Label(
            top_frame,
            text="\u2699\uFE0F",
            font=("Segoe UI Emoji", 14),
            fg=COLOR_TEXT_SECONDARY,
            bg=COLOR_BG,
            cursor="hand2",
        )
        btn_settings.pack(side=tk.RIGHT, padx=(8, 0))
        btn_settings.bind("<Button-1>", lambda e: self._open_settings())

        # 搜索栏容器
        search_frame = tk.Frame(top_frame, bg=COLOR_BG)
        search_frame.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(12, 4))

        # 搜索框背景
        search_bg = tk.Frame(
            search_frame,
            bg=COLOR_SEARCH_BG,
            highlightbackground=COLOR_SEARCH_BORDER,
            highlightcolor=COLOR_PRIMARY,
            highlightthickness=1,
        )
        search_bg.pack(fill=tk.X)

        # 搜索图标
        icon_label = tk.Label(
            search_bg,
            text="\uD83D\uDD0D",
            font=("Segoe UI Emoji", 10),
            fg=COLOR_TEXT_SECONDARY,
            bg=COLOR_SEARCH_BG,
        )
        icon_label.pack(side=tk.LEFT, padx=(8, 4), pady=4)

        # 搜索输入框
        self.search_var = tk.StringVar()
        self._has_text = False
        self.search_var.trace_add("write", lambda *_: self._on_search())
        self.search_entry = tk.Entry(
            search_bg,
            textvariable=self.search_var,
            font=FONT_SEARCH,
            fg=COLOR_TEXT_SECONDARY,
            bg=COLOR_SEARCH_BG,
            bd=0,
            highlightthickness=0,
            relief="flat",
        )
        self.search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=4, padx=(0, 8))
        self.search_entry.insert(0, "搜索历史记录...")
        self.search_entry.bind("<FocusIn>", self._on_search_focus)
        self.search_entry.bind("<FocusOut>", self._on_search_blur)

        # 清除按钮（默认隐藏）
        self.clear_btn = tk.Label(
            search_bg,
            text="\u2716",
            font=("Segoe UI Emoji", 8),
            fg=COLOR_TEXT_SECONDARY,
            bg=COLOR_SEARCH_BG,
            cursor="hand2",
        )
        self.clear_btn.bind("<Button-1>", lambda e: self._clear_search())

    def _on_search_focus(self, event):
        if self.search_var.get() == "搜索历史记录...":
            self.search_entry.delete(0, tk.END)
            self.search_entry.configure(fg=COLOR_TEXT_PRIMARY)

    def _on_search_blur(self, event):
        if not self.search_var.get().strip():
            self.search_entry.delete(0, tk.END)
            self.search_entry.insert(0, "搜索历史记录...")
            self.search_entry.configure(fg=COLOR_TEXT_SECONDARY)

    def _clear_search(self):
        self.search_var.set("")
        self._on_search_focus(None)
        self._on_search()

    def _build_card_list(self):
        container = tk.Frame(self.root, bg=COLOR_BG)
        container.pack(fill=tk.BOTH, expand=True, padx=14, pady=(0, 14))

        # 自定义浅色滚动条
        style = ttk.Style()
        style.configure(
            "Custom.Vertical.TScrollbar",
            background=COLOR_SCROLLBAR,
            troughcolor=COLOR_BG,
            bordercolor=COLOR_BG,
            arrowcolor=COLOR_SCROLLBAR,
        )

        self.canvas = tk.Canvas(
            container,
            bg=COLOR_BG,
            highlightthickness=0,
            bd=0,
        )
        scrollbar = ttk.Scrollbar(
            container,
            orient="vertical",
            command=self.canvas.yview,
            style="Custom.Vertical.TScrollbar",
        )
        self.scrollable_frame = tk.Frame(self.canvas, bg=COLOR_BG)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )

        self.canvas_window = self.canvas.create_window(
            (0, 0), window=self.scrollable_frame, anchor="nw"
        )
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.canvas.bind("<Enter>", lambda e: self._bind_mousewheel())
        self.canvas.bind("<Leave>", lambda e: self._unbind_mousewheel())
        self.root.bind("<Configure>", self._on_window_resize)

        self._load_items()

    def _on_window_resize(self, event):
        if event.widget == self.root:
            width = event.width - 42
            if width > 100:
                self.canvas.itemconfig(self.canvas_window, width=width)
                self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _bind_mousewheel(self):
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _unbind_mousewheel(self):
        self.canvas.unbind_all("<MouseWheel>")

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _on_search(self):
        if not hasattr(self, "scrollable_frame"):
            return
        keyword = self.search_var.get().strip()
        is_placeholder = (keyword == "搜索历史记录...")
        if is_placeholder:
            keyword = ""

        # 清除按钮显隐
        if keyword and not self._has_text:
            self.clear_btn.pack(side=tk.RIGHT, padx=(0, 6))
            self._has_text = True
        elif not keyword and self._has_text:
            self.clear_btn.pack_forget()
            self._has_text = False

        self._load_items(keyword)

    def _load_items(self, keyword=None, force=False):
        if keyword:
            items = search_items(keyword)
        else:
            items = get_all_items()

        # 数据无变化时跳过重建，消除闪烁
        if not force:
            new_count = len(items)
            new_first_id = items[0]["id"] if items else None
            if new_count == self._cached_count and new_first_id == self._cached_first_id:
                return
        self._cached_count = len(items)
        self._cached_first_id = items[0]["id"] if items else None

        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        if not items:
            self._show_empty_state()
            return

        for item in items:
            card = CardFrame(
                self.scrollable_frame,
                item_data=item,
                on_refresh=lambda: self._load_items(self.search_var.get().strip(), force=True),
            )
            card.pack(fill=tk.X, pady=(0, CARD_MARGIN_BOTTOM))

    def _show_empty_state(self):
        frame = tk.Frame(self.scrollable_frame, bg=COLOR_BG)
        frame.pack(expand=True, fill=tk.BOTH, pady=80)

        # 大图标
        icon_label = tk.Label(
            frame,
            text="\uD83D\uDCCB",
            font=("Segoe UI Emoji", 48),
            fg=COLOR_EMPTY_ICON,
            bg=COLOR_BG,
        )
        icon_label.pack()

        # 主文字
        tk.Label(
            frame,
            text="还没有历史记录",
            font=FONT_EMPTY_TITLE,
            fg=COLOR_TEXT_SECONDARY,
            bg=COLOR_BG,
        ).pack(pady=(10, 4))

        # 提示文字
        tk.Label(
            frame,
            text="复制文字或图片后会自动显示在这里",
            font=FONT_EMPTY_HINT,
            fg=COLOR_TEXT_SECONDARY,
            bg=COLOR_BG,
        ).pack()

    def _open_settings(self):
        from src.ui.settings_window import SettingsWindow
        SettingsWindow(self.root)

    def refresh(self):
        keyword = self.search_var.get().strip()
        if keyword == "搜索历史记录...":
            keyword = ""
        self._load_items(keyword)

    def run(self):
        self.root.mainloop()
