"""Tkinter GUI for the Scientific Calculator.

This provides a simple calculator UI that uses calculator.core.safe_eval to
evaluate expressions. It includes a degrees/radians toggle for trig functions
and a small history list.
"""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from calculator.core import safe_eval


class CalculatorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Scientific Calculator')
        self.geometry('420x520')

        self.degrees = tk.BooleanVar(value=False)
        self._create_widgets()

    def _create_widgets(self):
        frame = ttk.Frame(self, padding=8)
        frame.pack(fill=tk.BOTH, expand=True)

        self.display = tk.Entry(frame, font=('Consolas', 18), justify=tk.RIGHT)
        self.display.pack(fill=tk.X, pady=(0, 8))

        top_row = ttk.Frame(frame)
        top_row.pack(fill=tk.X, pady=(0, 8))

        ttk.Checkbutton(top_row, text='Degrees', variable=self.degrees).pack(side=tk.LEFT)

        btns = [
            ['7', '8', '9', '/', 'sin'],
            ['4', '5', '6', '*', 'cos'],
            ['1', '2', '3', '-', 'tan'],
            ['0', '.', '^', '+', 'log'],
            ['(', ')', 'Ans', 'C', '='],
        ]

        for r, row in enumerate(btns):
            row_frame = ttk.Frame(frame)
            row_frame.pack(fill=tk.X)
            for c, key in enumerate(row):
                btn = ttk.Button(row_frame, text=key, command=lambda k=key: self._on_button(k))
                btn.pack(side=tk.LEFT, expand=True, fill=tk.BOTH, padx=2, pady=2)

        # history
        hist_label = ttk.Label(frame, text='History')
        hist_label.pack(anchor=tk.W, pady=(8, 0))
        self.history = tk.Listbox(frame, height=8)
        self.history.pack(fill=tk.BOTH, expand=True, pady=(0, 8))

    def _on_button(self, key: str):
        if key == 'C':
            self.display.delete(0, tk.END)
            return

        if key == '=':
            expr = self.display.get().strip()
            if not expr:
                return
            try:
                result = safe_eval(expr, degrees=self.degrees.get())
            except Exception as e:
                self.display.delete(0, tk.END)
                self.display.insert(0, f'Error: {e}')
                return
            self.history.insert(0, f'{expr} = {result}')
            self.display.delete(0, tk.END)
            self.display.insert(0, str(result))
            return

        if key == 'Ans':
            # insert last result if available
            if self.history.size() > 0:
                last = self.history.get(0)
                # last looks like 'expr = result'
                if '=' in last:
                    ans = last.split('=')[-1].strip()
                    self.display.insert(tk.END, ans)
            return

        # functions insert like 'sin(' etc.
        if key in ('sin', 'cos', 'tan', 'log'):
            self.display.insert(tk.END, f'{key}(')
            return

        # insert other characters
        self.display.insert(tk.END, key)


def run_app():
    app = CalculatorApp()
    app.mainloop()


if __name__ == '__main__':
    run_app()
