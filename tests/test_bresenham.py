import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import bresenham


def test_garis_horizontal():
    assert bresenham.bresenham_line(1, 2, 4, 2) == [
        (1, 2), (2, 2), (3, 2), (4, 2)
    ]


def test_garis_vertikal():
    assert bresenham.bresenham_line(3, 1, 3, 4) == [
        (3, 1), (3, 2), (3, 3), (3, 4)
    ]


def test_garis_diagonal():
    assert bresenham.bresenham_line(0, 0, 3, 3) == [
        (0, 0), (1, 1), (2, 2), (3, 3)
    ]


def test_garis_miring_dan_semua_titik_berdekatan():
    points = bresenham.bresenham_line(0, 0, 2, 5)

    assert points[0] == (0, 0)
    assert points[-1] == (2, 5)
    assert len(points) == 6
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        assert max(abs(x1 - x0), abs(y1 - y0)) == 1


def test_garis_ke_arah_negatif():
    assert bresenham.bresenham_line(2, 2, -1, -1) == [
        (2, 2), (1, 1), (0, 0), (-1, -1)
    ]


def test_titik_awal_dan_akhir_sama():
    assert bresenham.bresenham_line(5, -2, 5, -2) == [(5, -2)]


if __name__ == "__main__":
    tests = [f for name, f in sorted(globals().items()) if name.startswith("test_")]
    for test in tests:
        test()
        print("OK  ", test.__name__)
    print(f"{len(tests)} tes lulus")