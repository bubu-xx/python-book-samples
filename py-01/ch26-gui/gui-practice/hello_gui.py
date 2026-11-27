import tkinter as tk
from tkinter import ttk

root = tk.Tk()
root.title("はじめての窓")

message = tk.StringVar(value="ボタンを押してください")


def on_click() -> None:
    message.set("押されました")


ttk.Label(root, textvariable=message).pack(padx=20, pady=10)
ttk.Button(root, text="押す", command=on_click).pack(padx=20, pady=10)

root.mainloop()
