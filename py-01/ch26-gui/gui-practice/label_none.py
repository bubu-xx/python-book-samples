import tkinter as tk
from tkinter import ttk

root = tk.Tk()
label = ttk.Label(root, text="ボタンを押してください").pack()
label.configure(text="押されました")
