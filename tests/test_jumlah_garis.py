import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import sierpinski_carpet
import sierpinski_triangle

# ---------- Sierpinski Carpet ----------

def test_carpet_jumlah_garis():
    for n in range(4):
        segments = sierpinski_carpet.generate(n, 81, (40.5, 40.5))
        assert len(segments) == 4 * 8 ** n


def test_carpet_validasi_laporan():
    assert len(sierpinski_carpet.generate(2, 81, (40.5, 40.5))) == 256


def test_carpet_batas_kedalaman():
    maks = sierpinski_carpet.MAX_DEPTH_CARPET
    assert len(sierpinski_carpet.generate(maks + 3, 81, (40.5, 40.5))) == 4 * 8 ** maks
    assert len(sierpinski_carpet.generate(-1, 81, (40.5, 40.5))) == 4


def test_carpet_di_dalam_bounding_box():
    size, cx, cy = 81, 100, 60
    for (x0, y0), (x1, y1) in sierpinski_carpet.generate(3, size, (cx, cy)):
        for x, y in ((x0, y0), (x1, y1)):
            assert cx - size / 2 <= x <= cx + size / 2
            assert cy - size / 2 <= y <= cy + size / 2


def test_carpet_pusat_kosong():
    # Pada n = 1 tidak ada titik ujung segmen di interior sub-persegi pusat (3..6).
    for (x0, y0), (x1, y1) in sierpinski_carpet.generate(1, 9, (4.5, 4.5)):
        for x, y in ((x0, y0), (x1, y1)):
            assert not (3 < x < 6 and 3 < y < 6)


def test_carpet_garis_horizontal_atau_vertikal():
    for (x0, y0), (x1, y1) in sierpinski_carpet.generate(2, 81, (40.5, 40.5)):
        assert x0 == x1 or y0 == y1

# ---------- Sierpinski Triangle ----------

def test_triangle_jumlah_garis():
    for n in range(6):
        segments = sierpinski_triangle.generate(n, 100, (80, 60))
        assert len(segments) == 3 ** (n + 1)


def test_triangle_validasi_laporan():
    assert len(sierpinski_triangle.generate(4, 100, (80, 60))) == 243


def test_triangle_batas_kedalaman():
    maks = sierpinski_triangle.MAX_DEPTH_TRIANGLE
    assert len(sierpinski_triangle.generate(maks + 3, 100, (80, 60))) == 3 ** (maks + 1)
    assert len(sierpinski_triangle.generate(-1, 100, (80, 60))) == 3


def test_triangle_titik_tengah():
    assert sierpinski_triangle.midpoint((4, 0), (0, 8)) == (2, 4)
    assert sierpinski_triangle.midpoint((0, 8), (8, 8)) == (4, 8)


def test_triangle_di_dalam_bounding_box():
    size, cx, cy = 100, 80, 60
    h = size * 3 ** 0.5 / 2
    for (x0, y0), (x1, y1) in sierpinski_triangle.generate(3, size, (cx, cy)):
        for x, y in ((x0, y0), (x1, y1)):
            assert cx - size / 2 <= x <= cx + size / 2
            assert cy - h / 2 - 1e-9 <= y <= cy + h / 2 + 1e-9

if __name__ == "__main__":
    tests = [f for name, f in sorted(globals().items()) if name.startswith("test_")]
    for t in tests:
        t()
        print("OK  ", t.__name__)
    print(f"{len(tests)} tes lulus")


