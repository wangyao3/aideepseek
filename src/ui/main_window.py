import tkinter as tk
from tkinter import ttk
import ttkbootstrap as ttkb

from src.database import init_database, get_all_items, search_items
from src.ui.card_frame import CardFrame

# 颜色
COLOR_BG = "#E8F4FD"
COLOR_PRIMARY = "#6CB4EE"


class MainWindow:
    """主窗口"""

    def __init__(self):
        init_database()

        self.root = ttkb.Window(
            title="历史粘贴板",
            themename="litera",
            size=(600, 700),
            minsize=(400, 500),
        )
        self.root.eval("tk::PlaceWindow . center")
        self.root.configure(bg=COLOR_BG)

        self._build_top_bar()
        self._build_card_list()

    def _build_top_bar(self):
        """顶部搜索栏 + 标题"""
        top_frame = ttk.Frame(self.root, padding=(10, 10))
        top_frame.pack(fill=tk.X)

        # 标题
        title = ttk.Label(
            top_frame,
            text="历史粘贴板",
            font=("Microsoft YaHei", 14, "bold"),
            foreground=COLOR_PRIMARY,
        )
        title.pack(side=tk.LEFT, padx=(0, 10))

        # 搜索框
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._on_search())
        search_entry = ttk.Entry(
            top_frame,
            textvariable=self.search_var,
            width=30,
            font=("Microsoft YaHei", 10),
        )
        search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        search_entry.insert(0, "")
        search_entry.bind("<FocusIn>", lambda e: self._show_placeholder(False))
        search_entry.bind("<FocusOut>", lambda e: self._show_placeholder(True))

        self.placeholder_active = False

        # 设置按钮（占位，后续实现）
        btn_settings = ttk.Button(
            top_frame,
            text="\u2699\uFE0F",
            width=3,
            command=self._open_settings,
        )
        btn_settings.pack(side=tk.RIGHT, padx=(5, 0))

    def _show_placeholder(self, show):
        entry = self.root.winfo_children()[0].winfo_children()[1]
        if show and not entry.get():
            entry.configure(foreground="gray")

    def _build_card_list(self):
        """可滚动的卡片列表"""
        container = ttk.Frame(self.root)
        container.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

        self.canvas = tk.Canvas(container, bg=COLOR_BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = ttk.Frame(self.canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )

        self.canvas_window = self.canvas.create_window(
            (0, 0), window=self.scrollable_frame, anchor="nw", width=560
        )
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 绑定鼠标滚轮
        self.canvas.bind("<Enter>", lambda e: self._bind_mousewheel())
        self.canvas.bind("<Leave>", lambda e: self._unbind_mousewheel())

        # 窗口大小变化时更新画布宽度
        self.root.bind("<Configure>", self._on_window_resize)

        self._load_items()

    def _on_window_resize(self, event):
        if event.widget == self.root:
            width = event.width - 40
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
        """搜索框输入时触发"""
        keyword = self.search_var.get().strip()
        self._load_items(keyword)

    def _load_items(self, keyword=None):
        """加载并显示卡片"""
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        if keyword:
            items = search_items(keyword)
        else:
            items = get_all_items()

        if not items:
            empty_label = ttk.Label(
                self.scrollable_frame,
                text="暂无记录\n复制文字或图片后会自动显示在这里",
                font=("Microsoft YaHei", 10),
                foreground="#7F8C8D",
                justify="center",
            )
            empty_label.pack(expand=True, pady=100)
            return

        for item in items:
            card = CardFrame(
                self.scrollable_frame,
                item_data=item,
                on_refresh=self._load_items,
            )
            card.pack(fill=tk.X, pady=(0, 8))

    def _open_settings(self):
        """打开设置窗口"""
        from src.ui.settings_window import SettingsWindow
        SettingsWindow(self.root)

    def refresh(self):
        """刷新卡片列表"""
        self._load_items(self.search_var.get().strip())

    def run(self):
        self.root.mainloop()
