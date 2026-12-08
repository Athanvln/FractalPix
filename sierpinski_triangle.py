"""Generator Sierpinski Triangle. Jumlah garis: N(n) = 3 * 3^n = 3^(n+1)."""

import math

from config import MAX_DEPTH_TRIANGLE
from transform import scale_about


def midpoint(p, q):
    return ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)

def triangle_edges(a, b, c):
    return [(a, b), (b, c), (c, a)]

def shrink_toward(vertex, triangle):
    """Skala 1/2 terhadap satu titik sudut: T(V) . S(1/2) . T(-V)."""
    return [scale_about(p, 0.5, vertex) for p in triangle]

def triangle_recursive(a, b, c, depth, out):
    """Membagi segitiga ABC secara rekursif dan menyimpan sisi-sisinya ke out."""
    # Base case: kedalaman habis -> gambar 3 sisi segitiga ini
    if depth == 0:
        out.extend(triangle_edges(a, b, c))
        return

    # Tiap sub-segitiga = segitiga ABC diskalakan 1/2 terhadap satu titik sudut.
    # Urutan: sudut A, sudut B, sudut C. Segitiga tengah tidak dibuat -> kosong.    
    tri = [a, b, c]
    for vertex in tri:
        sa, sb, sc = shrink_toward(vertex, tri)
        triangle_recursive(sa, sb, sc, depth - 1, out)

def generate(depth, size, center):
    depth = max(0, min(int(depth), MAX_DEPTH_TRIANGLE))

    cx, cy = center
    h = size * math.sqrt(3) / 2

    a = (cx, cy - h / 2)              # puncak
    b = (cx - size / 2, cy + h / 2)   # kiri bawah
    c = (cx + size / 2, cy + h / 2)   # kanan bawah

    segments = []
    triangle_recursive(a, b, c, depth, segments)
    return segments