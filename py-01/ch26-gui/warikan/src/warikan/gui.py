"""割り勘の計算をする画面。"""

import tkinter as tk
from tkinter import messagebox, ttk

from warikan.core import change, split_bill

INITIAL_MESSAGE = "金額と人数を入れてください"


def parse_int(text: str, label: str) -> int:
    """入力欄の文字を整数に直す。直せなければ ValueError を送出する。"""
    try:
        return int(text)
    except ValueError as e:
        raise ValueError(f"{label}には整数を入れてください: {text!r}") from e


def make_message(total_text: str, people_text: str, unit_text: str) -> str:
    """3つの入力欄の文字から、結果の表示を作る。"""
    total = parse_int(total_text, "合計金額")
    people = parse_int(people_text, "人数")
    unit = parse_int(unit_text, "集める単位")
    if unit < 1:
        raise ValueError(f"集める単位は1以上にしてください: {unit}")
    per_person = split_bill(total, people, unit)
    return f"1人 {per_person:,} 円（おつり {change(total, people, unit):,} 円）"


class WarikanApp:
    """割り勘の画面。"""

    def __init__(self, root: tk.Tk) -> None:
        root.title("割り勘")
        root.columnconfigure(0, weight=1)
        frame = ttk.Frame(root, padding=12)
        frame.grid(column=0, row=0, sticky="ew")
        frame.columnconfigure(1, weight=1)

        self.total = tk.StringVar()
        self.people = tk.StringVar()
        self.unit = tk.StringVar(value="1")
        self.result = tk.StringVar(value=INITIAL_MESSAGE)

        labels = ["合計金額（円）", "人数", "集める単位（円）"]
        variables = [self.total, self.people, self.unit]
        entries = []
        for row, (label, variable) in enumerate(zip(labels, variables)):
            ttk.Label(frame, text=label).grid(column=0, row=row, sticky="w")
            entry = ttk.Entry(frame, textvariable=variable, width=12)
            entry.grid(column=1, row=row, sticky="ew", pady=2)
            entries.append(entry)

        button = ttk.Button(frame, text="計算する", command=self.calculate)
        button.grid(column=1, row=3, sticky="e", pady=6)
        ttk.Label(frame, textvariable=self.result).grid(
            column=0, row=4, columnspan=2, sticky="w"
        )
        root.bind("<Return>", lambda event: self.calculate())
        entries[0].focus()

    def calculate(self) -> None:
        """入力欄の文字で計算し、結果を表示する。"""
        try:
            message = make_message(self.total.get(), self.people.get(), self.unit.get())
        except ValueError as e:
            messagebox.showerror("入力の誤り", str(e))
            return
        self.result.set(message)


def main() -> None:
    root = tk.Tk()
    WarikanApp(root)
    root.mainloop()
