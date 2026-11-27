import tkinter as tk
from tkinter import ttk

root = tk.Tk()
root.title("タイマー")
remaining = tk.IntVar(value=3)
status = tk.StringVar(value="数えています")
ttk.Label(root, textvariable=remaining).pack(padx=40, pady=(16, 4))
ttk.Label(root, textvariable=status).pack(padx=40, pady=(4, 16))


def tick() -> None:
    """1秒ごとに呼ばれ、残りを1つ減らす。"""
    if remaining.get() > 0:
        remaining.set(remaining.get() - 1)
        root.after(1000, tick)
    else:
        status.set("時間です")


root.after(1000, tick)
root.mainloop()
