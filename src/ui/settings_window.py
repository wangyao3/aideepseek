import tkinter as tk
from tkinter import ttk
import ttkbootstrap as ttkb

from src.config import load_config, save_config, set_auto_start


class SettingsWindow:
    """设置窗口"""

    def __init__(self, parent):
        self.dialog = ttkb.Toplevel(parent)
        self.dialog.title("设置")
        self.dialog.geometry("400x300")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()

        # 居中
        self.dialog.eval("tk::PlaceWindow . center")

        self.config = load_config()
        self._build_ui()

    def _build_ui(self):
        main_frame = ttk.Frame(self.dialog, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 保存期限
        ttk.Label(
            main_frame,
            text="保存期限",
            font=("Microsoft YaHei", 11, "bold"),
        ).pack(anchor="w")

        self.retention_var = tk.IntVar(value=self.config.get("retention_days", 3))

        days_frame = ttk.Frame(main_frame)
        days_frame.pack(fill=tk.X, pady=(5, 20))

        for days in [1, 3, 5]:
            rb = ttk.Radiobutton(
                days_frame,
                text=f"{days}天",
                variable=self.retention_var,
                value=days,
            )
            rb.pack(side=tk.LEFT, padx=(0, 20))

        # 分割线
        ttk.Separator(main_frame, orient="horizontal").pack(fill=tk.X, pady=10)

        # 开机自启
        self.auto_start_var = tk.BooleanVar(value=self.config.get("auto_start", False))
        cb = ttk.Checkbutton(
            main_frame,
            text="开机自动启动",
            variable=self.auto_start_var,
            onvalue=True,
            offvalue=False,
        )
        cb.pack(anchor="w", pady=(0, 20))

        # 保存按钮
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=(10, 0))

        btn_save = ttkb.Button(
            btn_frame,
            text="保存",
            bootstyle="primary",
            command=self._on_save,
        )
        btn_save.pack(side=tk.RIGHT, padx=(10, 0))

        btn_cancel = ttkb.Button(
            btn_frame,
            text="取消",
            command=self.dialog.destroy,
        )
        btn_cancel.pack(side=tk.RIGHT)

    def _on_save(self):
        """保存设置"""
        self.config["retention_days"] = self.retention_var.get()
        self.config["auto_start"] = self.auto_start_var.get()

        save_config(self.config)
        set_auto_start(self.config["auto_start"])

        self.dialog.destroy()
