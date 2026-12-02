"""Generator Sierpinski Carpet. Jumlah garis: N(n) = 4 * 8^n."""

# sementara di sini dulu, nanti dipindah ke config.py.
MAX_DEPTH_CARPET = 4
GAP_RATIO = 0.15

def square_edges(x, y, s):
    a, b, c, d = (x, y), (x + s, y), (x + s, y + s), (x, y + s)
    return [(a, b), (b, c), (c, d), (d, a)]


def carpet_recursive(x, y, s, depth, out):
    if depth == 0:
        g = s * GAP_RATIO
        out.extend(square_edges(x + g, y + g, s - 2 * g))
        return

    sub = s / 3
    for j in range(3):
        for i in range(3):
            if (i, j) == (1, 1):  # sub-persegi pusat dikosongkan
                continue
            carpet_recursive(x + i * sub, y + j * sub, sub, depth - 1, out)


def generate(depth, size, center):
    """Mengembalikan list segmen ((x0, y0), (x1, y1)) dalam satuan sel grid."""
    depth = max(0, min(int(depth), MAX_DEPTH_CARPET))
    x = center[0] - size / 2
    y = center[1] - size / 2

    segments = []
    carpet_recursive(x, y, size, depth, segments)
    return segments
