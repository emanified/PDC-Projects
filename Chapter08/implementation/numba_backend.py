"""Numba: compiles the Python loops and spreads the rows over all CPU cores."""
import numba
import numpy as np


@numba.njit(parallel=True)
def edges(img):
    rows, cols = img.shape
    out = np.zeros_like(img)
    for r in numba.prange(1, rows - 1):       # parallel loop
        for c in range(1, cols - 1):
            gx = (img[r-1, c+1] + 2 * img[r, c+1] + img[r+1, c+1]
                  - img[r-1, c-1] - 2 * img[r, c-1] - img[r+1, c-1])
            gy = (img[r+1, c-1] + 2 * img[r+1, c] + img[r+1, c+1]
                  - img[r-1, c-1] - 2 * img[r-1, c] - img[r-1, c+1])
            out[r, c] = min(abs(gx) + abs(gy), 255)
    return out


def prepare():
    edges(np.zeros((4, 4), dtype=np.float32))  # the first call compiles
    return f"{numba.get_num_threads()} CPU threads"
