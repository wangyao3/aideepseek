import tkinter as tk
from tkinter import ttk

from src.config import load_config, save_config, set_auto_start
from src.ui.theme import *


class SettingsWindow:
    """设置窗口"""

    def __init__(self, parent):
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("设置")
        self.dialog.geometry("380x380")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        self.dialog.configure(bg=COLOR_CARD_BG)

        # 居中显示
        self.dialog.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - 380) // 2
        y = parent.winfo_y() + (parent.winfo_height() - 340) // 2
        self.dialog.geometry(f"+{x}+{y}")

        self.config = load_config()
        self._build_ui()

    def _build_ui(self):
        main_frame = tk.Frame(self.dialog, bg=COLOR_CARD_BG, padx=24, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 保存期限标题
        tk.Label(
            main_frame,
            text="保存期限",
            font=(FONT_FAMILY, 11, "bold"),
            fg=COLOR_TEXT_PRIMARY,
            bg=COLOR_CARD_BG,
        ).pack(anchor="w")

        self.retention_var = tk.IntVar(value=self.config.get("retention_days", 3))

        days_frame = tk.Frame(main_frame, bg=COLOR_CARD_BG)
        days_frame.pack(fill=tk.X, pady=(8, 18))

        for days in [1, 3, 5]:
            rb = ttk.Radiobutton(
                days_frame,
                text=f"{days}天",
                variable=self.retention_var,
                value=days,
            )
            rb.pack(side=tk.LEFT, padx=(0, 24))

        # 分割线
        sep = tk.Frame(main_frame, height=1, bg=COLOR_CARD_BORDER)
        sep.pack(fill=tk.X, pady=6)

        # 开机自启
        self.auto_start_var = tk.BooleanVar(value=self.config.get("auto_start", False))
        cb = ttk.Checkbutton(
            main_frame,
            text="开机自动启动",
            variable=self.auto_start_var,
            onvalue=True,
            offvalue=False,
        )
        cb.pack(anchor="w", pady=(14, 0))

        # 启动时最小化到托盘
        self.start_minimized_var = tk.BooleanVar(
            value=self.config.get("start_minimized", True)
        )
        cb_min = ttk.Checkbutton(
            main_frame,
            text="启动时最小化到托盘",
            variable=self.start_minimized_var,
            onvalue=True,
            offvalue=False,
        )
        cb_min.pack(anchor="w", pady=(14, 0))

        # 分割线
        sep2 = tk.Frame(main_frame, height=1, bg=COLOR_CARD_BORDER)
        sep2.pack(fill=tk.X, pady=6)

        # 桌面悬停窗
        tk.Label(
            main_frame,
            text="桌面悬停窗",
            font=(FONT_FAMILY, 11, "bold"),
            fg=COLOR_TEXT_PRIMARY,
            bg=COLOR_CARD_BG,
        ).pack(anchor="w", pady=(10, 0))

        self.float_enabled_var = tk.BooleanVar(
            value=self.config.get("float_enabled", True)
        )
        cb_float = ttk.Checkbutton(
            main_frame,
            text="启用桌面悬停功能",
            variable=self.float_enabled_var,
            onvalue=True,
            offvalue=False,
        )
        cb_float.pack(anchor="w", pady=(6, 0))

        # 按钮区域
        btn_frame = tk.Frame(main_frame, bg=COLOR_CARD_BG)
        btn_frame.pack(fill=tk.X, pady=(20, 0))

        btn_save = tk.Button(
            btn_frame,
            text="保存",
            font=(FONT_FAMILY, 10),
            bg=COLOR_PRIMARY,
            fg="#FFFFFF",
            bd=0,
            padx=20,
            pady=4,
            cursor="hand2",
            activebackground=COLOR_PRIMARY_DARK,
            activeforeground="#FFFFFF",
            command=self._on_save,
        )
        btn_save.pack(side=tk.RIGHT, padx=(8, 0))

        btn_cancel = tk.Button(
            btn_frame,
            text="取消",
            font=(FONT_FAMILY, 10),
            bg=COLOR_CARD_BG,
            fg=COLOR_TEXT_SECONDARY,
            bd=1,
            padx=16,
            pady=4,
            cursor="hand2",
            command=self.dialog.destroy,
        )
        btn_cancel.pack(side=tk.RIGHT)

    def _on_save(self):
        self.config["retention_days"] = self.retention_var.get()
        self.config["auto_start"] = self.auto_start_var.get()
        self.config["start_minimized"] = self.start_minimized_var.get()
        self.config["float_enabled"] = self.float_enabled_var.get()
        save_config(self.config)
        set_auto_start(self.config["auto_start"])
        self.dialog.destroy()
