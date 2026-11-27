import tkinter as tk
from tkinter import ttk

root = tk.Tk()
root.title("入力の練習")
root.columnconfigure(0, weight=1)

frame = ttk.Frame(root, padding=12)
frame.grid(column=0, row=0, sticky="ew")
frame.columnconfigure(1, weight=1)

name = tk.StringVar()
greeting = tk.StringVar()


def greet() -> None:
    greeting.set(f"こんにちは、{name.get()}さん")


ttk.Label(frame, text="名前").grid(column=0, row=0, sticky="w")
ttk.Entry(frame, textvariable=name, width=16).grid(column=1, row=0, sticky="ew")
ttk.Button(frame, text="あいさつ", command=greet).grid(column=1, row=1, sticky="e")
ttk.Label(frame, textvariable=greeting).grid(column=0, row=2, columnspan=2, sticky="w")

root.mainloop()
