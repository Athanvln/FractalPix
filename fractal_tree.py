import math
from transform import rotate_about, scale_about

RATIO = 0.7           # faktor skala cabang r (laporan: r <= 0.7)
BASE_LENGTH = 0.28    # panjang batang awal, proporsi tinggi grid (100%)


def generate(depth, size=1.0, angle=25, grid_w=160, grid_h=116):
    """
    depth : kedalaman rekursi n -> jumlah garis = 2**n - 1
    size  : faktor ukuran pola (1.0 = 100%)
    angle : sudut percabangan theta dalam derajat (kiri = kanan)
    """
    if depth <= 0:
        return []

    length = grid_h * BASE_LENGTH * size
    base = (grid_w / 2, grid_h - 1)

    # Batang induk: arah 90 derajat (ke atas). Sumbu Y layar ke bawah,
    # jadi y1 = y0 - L * sin(alpha).
    alpha = math.radians(90)
    tip = (base[0] + length * math.cos(alpha),
           base[1] - length * math.sin(alpha))

    lines = []
    _grow(base, tip, depth, angle, lines)
    return lines


def _grow(p0, p1, depth, theta, lines):
    lines.append((p0, p1))
    if depth <= 1:
        return

    # vektor batang induk diteruskan dari ujung p1
    ext = (p1[0] + (p1[0] - p0[0]), p1[1] + (p1[1] - p0[1]))

    # skala r terhadap p1, lalu rotasi +-theta terhadap p1
    scaled = scale_about(ext, RATIO, p1)
    right = rotate_about(scaled, +theta, p1)   # searah jarum jam
    left = rotate_about(scaled, -theta, p1)    # berlawanan jarum jam

    _grow(p1, right, depth - 1, theta, lines)
    _grow(p1, left, depth - 1, theta, lines)
