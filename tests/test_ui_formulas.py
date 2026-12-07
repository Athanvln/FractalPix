import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from formula_popup import FormulaPopup
from ui import FractalUIState


def formula_lines(fractal_type, depth):
    state = FractalUIState(fractal_type=fractal_type, recursion_depth=depth)
    return FormulaPopup._formula_lines(state)


def test_tree_formula_shows_current_line_count():
    assert "Sekarang d=4: 15 garis." in formula_lines("Fractal Tree", 4)


def test_triangle_formula_shows_current_line_count():
    lines = formula_lines("Sierpinski Triangle", 4)
    assert "Jumlah garis: T(0)=3; T(n)=3*T(n-1)=3^(n+1)." in lines
    assert "Sekarang d=4: 243 garis." in lines


def test_carpet_formula_shows_current_line_count():
    lines = formula_lines("Sierpinski Carpet", 2)
    assert "Jumlah garis: C(n)=4*S(n)=4*8^n." in lines
    assert "Sekarang d=2: 256 garis." in lines


if __name__ == "__main__":
    tests = [f for name, f in sorted(globals().items()) if name.startswith("test_")]
    for test in tests:
        test()
        print("OK  ", test.__name__)
    print(f"{len(tests)} tes lulus")
