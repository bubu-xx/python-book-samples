"""Ruff の S の規則が、何を見つけるかを試す。"""

import sqlite3
import subprocess


def find(conn: sqlite3.Connection, sku: str) -> list[tuple[str]]:
    return conn.execute(f"SELECT name FROM products WHERE sku = '{sku}'").fetchall()


def show(sku: str) -> None:
    subprocess.run(f"echo 品番: {sku}", shell=True)
