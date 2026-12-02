"""Konstanta bersama FractalPix. Nilai di sini mengikuti yang sudah dipakai di kode."""

# Jenis pola
FRACTAL_TYPES = ["Fractal Tree", "Sierpinski Triangle", "Sierpinski Carpet"]

# Kedalaman rekursi maksimum per pola
MAX_DEPTH_TREE = 12
MAX_DEPTH_TRIANGLE = 7
MAX_DEPTH_CARPET = 4

# Nilai awal dan rentang parameter UI
DEFAULT_DEPTH = 5
DEFAULT_SCALE = 120
SCALE_MIN, SCALE_MAX = 50, 150
DEFAULT_ANGLE = 30
ANGLE_MIN, ANGLE_MAX = 0, 90
DEFAULT_PIXEL_SIZE = 5

# Warna awal (RGB)
DEFAULT_PATTERN_COLOR = (0, 255, 0)
DEFAULT_BG_COLOR = (26, 26, 26)

# Folder hasil Export PNG
OUTPUT_DIR = "output"
