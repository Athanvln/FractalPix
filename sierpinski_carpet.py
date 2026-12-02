"""Generator Sierpinski Carpet. Jumlah garis: N(n) = 4 * 8^n."""

from transform import apply, mat_mul, scaling, translation

# sementara di sini dulu, nanti dipindah ke config.py.
MAX_DEPTH_CARPET = 4
GAP_RATIO = 0.15

# Persegi satuan (0,0)-(1,1); posisi dan ukuran sebenarnya diatur oleh matriks.
UNIT_SQUARE = [(0, 0), (1, 0), (1, 1), (0, 1)]

# Celah tepi: skala (1 - 2g) lalu translasi sejauh g.
SHRINK = mat_mul(translation(GAP_RATIO, GAP_RATIO),
                 scaling(1 - 2 * GAP_RATIO, 1 - 2 * GAP_RATIO))

# Sub-persegi (i, j): skala 1/3 lalu translasi ke sel (i, j). Pusat (1, 1) dikosongkan.
SUB_MATRICES = [mat_mul(translation(i / 3, j / 3), scaling(1 / 3, 1 / 3))
                for j in range(3) for i in range(3) if (i, j) != (1, 1)]


def square_edges(m):
    m = mat_mul(m, SHRINK)
    a, b, c, d = (apply(m, p) for p in UNIT_SQUARE)
    return [(a, b), (b, c), (c, d), (d, a)]


def carpet_recursive(m, depth, out):
    if depth == 0:
        out.extend(square_edges(m))
        return

    for sub in SUB_MATRICES:
        carpet_recursive(mat_mul(m, sub), depth - 1, out)


def generate(depth, size, center):
    """Mengembalikan list segmen ((x0, y0), (x1, y1)) dalam satuan sel grid."""
    depth = max(0, min(int(depth), MAX_DEPTH_CARPET))
    x = center[0] - size / 2
    y = center[1] - size / 2

    # Persegi induk: skala ke ukuran size, lalu translasi ke kiri-atas (x, y).
    m = mat_mul(translation(x, y), scaling(size, size))

    segments = []
    carpet_recursive(m, depth, segments)
    return segments
