import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from formula_popup import FormulaPopup
from ui import FractalUIState


def formula_lines(fractal_type, depth):
    state = FractalUIState(fractal_type=fractal_type, recursion_depth=depth)
    return FormulaPopup._formula_lines(state)


def test_tree_formula_shows_current_line_count():
    lines = formula_lines("Fractal Tree", 4)
    assert "Cara terbentuk:" in lines
    assert "Contoh kedalaman 4: 2 pangkat 4 - 1 = 15 garis." in lines


def test_triangle_formula_shows_current_line_count():
    lines = formula_lines("Sierpinski Triangle", 4)
    assert "Contoh kedalaman 4: 81 segitiga x 3" in lines
    assert "= 243 garis." in lines


def test_carpet_formula_shows_current_line_count():
    lines = formula_lines("Sierpinski Carpet", 2)
    assert "Jumlah petak akhir = 8 pangkat kedalaman." in lines
    assert "Total garis: 64 x 4 = 256." in lines


if __name__ == "__main__":
    tests = [f for name, f in sorted(globals().items()) if name.startswith("test_")]
    for test in tests:
        test()
        print("OK  ", test.__name__)
    print(f"{len(tests)} tes lulus")
