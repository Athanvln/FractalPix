import math

def identity():
    return [[1, 0, 0], [0, 1, 0], [0, 0, 1]]


def mat_mul(a, b):
    """Perkalian matriks 3x3: a @ b."""
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)]
            for i in range(3)]


def translation(tx, ty):
    return [[1, 0, tx], [0, 1, ty], [0, 0, 1]]


def scaling(sx, sy):
    return [[sx, 0, 0], [0, sy, 0], [0, 0, 1]]


def rotation(degrees):
    """Matriks rotasi R(theta) standar.
    Karena sumbu Y Pygame mengarah ke bawah, theta positif tampak
    searah jarum jam di layar."""
    t = math.radians(degrees)
    c, s = math.cos(t), math.sin(t)
    return [[c, -s, 0], [s, c, 0], [0, 0, 1]]


def apply(m, point):
    """Kenakan matriks m ke titik (x, y), hasilnya (x', y') float."""
    x, y = point
    return (m[0][0] * x + m[0][1] * y + m[0][2],
            m[1][0] * x + m[1][1] * y + m[1][2])


def rotate_about(point, degrees, pivot):
    """Putar titik terhadap pivot: T(pivot) . R . T(-pivot)."""
    px, py = pivot
    m = mat_mul(translation(px, py),
                mat_mul(rotation(degrees), translation(-px, -py)))
    return apply(m, point)


def scale_about(point, factor, pivot):
    """Skala titik terhadap pivot: T(pivot) . S . T(-pivot)."""
    px, py = pivot
    m = mat_mul(translation(px, py),
                mat_mul(scaling(factor, factor), translation(-px, -py)))
    return apply(m, point)
