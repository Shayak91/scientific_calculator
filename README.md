# Scientific Calculator

This is a small Scientific Calculator implemented in Python.

Features:
- Safe expression evaluation using Python's ast module
- Trigonometric functions (sin/cos/tan) with degrees/radians toggle
- Log, sqrt, factorial, power, mod, parentheses
- Tkinter GUI with history and basic buttons

Requirements:
- Python 3.8+

Run GUI:

    python main.py

Run tests:

    pytest -q

Notes:
- The evaluator uses a whitelist of functions and operators. Avoid passing
  arbitrary code — the evaluator will raise EvalError for unsupported nodes.
