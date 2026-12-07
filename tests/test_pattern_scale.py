import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import main
from ui import FractalUIState


def test_max_safe_scale_keeps_all_patterns_inside_grid():
    cols, rows = 24, 24
    cases = [
        ("Fractal Tree", 12, 90),
        ("Sierpinski Triangle", 7, 30),
        ("Sierpinski Carpet", 4, 30),
    ]

    for fractal_type, depth, angle in cases:
        scale = main.max_safe_pattern_scale(fractal_type, depth, angle, cols, rows)
        state = FractalUIState(
            fractal_type=fractal_type,
            recursion_depth=depth,
            pattern_scale=scale,
            branch_angle=angle,
            grid_cols=cols,
            grid_rows=rows,
        )
        segments = main.build_segments(state, cols, rows)

        assert all(
            2 <= x <= cols - 3 and 2 <= y <= rows - 3
            for segment in segments
            for x, y in segment
        )


if __name__ == "__main__":
    tests = [f for name, f in sorted(globals().items()) if name.startswith("test_")]
    for test in tests:
        test()
        print("OK  ", test.__name__)
    print(f"{len(tests)} tes lulus")
