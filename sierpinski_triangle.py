import math

MAX_DEPTH_TRIANGLE = 7


def midpoint(p, q):
    return ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)

def triangle_edges(a, b, c):
    return [(a, b), (b, c), (c, a)]

def triangle_recursive(a, b, c, depth, out):
    if depth == 0:
        out.extend(triangle_edges(a, b, c))
        return

    m_ab = midpoint(a, b)
    m_bc = midpoint(b, c)
    m_ca = midpoint(c, a)

    triangle_recursive(a, m_ab, m_ca, depth - 1, out)   # sudut A
    triangle_recursive(m_ab, b, m_bc, depth - 1, out)   # sudut B
    triangle_recursive(m_ca, m_bc, c, depth - 1, out)   # sudut C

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