import math
from calculator.core import safe_eval, EvalError


def test_basic_arithmetic():
    assert safe_eval('1+2*3') == 7
    assert safe_eval('(2+3)/5') == 1.0


def test_power_and_mod():
    assert safe_eval('2^3') == 8  # caret converts to **
    assert safe_eval('10 % 3') == 1


def test_trig_radians():
    # sin(pi/2) == 1
    res = safe_eval('sin(pi/2)')
    assert abs(res - 1.0) < 1e-9


def test_trig_degrees_toggle():
    # when degrees=True, sin(90) -> 1
    res = safe_eval('sin(90)', degrees=True)
    assert abs(res - 1.0) < 1e-9


def test_log_and_factorial():
    assert safe_eval('log(1)') == 0.0
    assert safe_eval('factorial(5)') == math.factorial(5)


def test_bad_input():
    try:
        safe_eval('__import__("os").system("rm -rf /")')
    except EvalError:
        assert True
    else:
        assert False, 'Unsafe code should not be allowed'
