"""
Chapter 8 Project: Image Filter Lab (heterogeneous computing)
-------------------------------------------------------------
Finds the edges in an image. The same small calculation is done for every
pixel (SIMD), which is the kind of work a GPU is made for. The CPU (host)
prepares the image, and each backend runs the filter in its own way:

  python   plain loops on one core        (small image only, it is slow)
  numpy    whole-array operations on the CPU
  numba    loops compiled for all CPU cores          (numba_backend.py)
  opencl   kernel for any GPU, Intel/AMD/NVIDIA      (opencl_backend.py)
  cuda     kernel for NVIDIA GPUs only               (cuda_backend.py)

A backend that is missing on this computer is skipped with the reason.

Run:  python image_filter.py [image size]
"""
import importlib
import sys
import time
from pathlib import Path

import numpy as np

OUTPUT = Path(__file__).parent / "output"
BACKENDS = ["numba_backend", "opencl_backend", "cuda_backend"]


def make_image(size):
    """A soft background with a bright circle and a dark square."""
    y, x = np.mgrid[0:size, 0:size].astype(np.float32) / size
    image = 60 + 40 * x
    image[(x - 0.35) ** 2 + (y - 0.4) ** 2 < 0.05] = 220
    image[(x > 0.6) & (x < 0.85) & (y > 0.55) & (y < 0.8)] = 10
    return image.astype(np.float32)


def edges_python(img):
    """Sobel filter: compares the neighbours left/right and above/below."""
    rows, cols = img.shape
    out = np.zeros_like(img)
    p = img.tolist()
    for r in range(1, rows - 1):
        for c in range(1, cols - 1):
            gx = (p[r-1][c+1] + 2 * p[r][c+1] + p[r+1][c+1]
                  - p[r-1][c-1] - 2 * p[r][c-1] - p[r+1][c-1])
            gy = (p[r+1][c-1] + 2 * p[r+1][c] + p[r+1][c+1]
                  - p[r-1][c-1] - 2 * p[r-1][c] - p[r-1][c+1])
            out[r, c] = min(abs(gx) + abs(gy), 255)
    return out


def edges_numpy(img):
    out = np.zeros_like(img)
    gx = (img[:-2, 2:] + 2 * img[1:-1, 2:] + img[2:, 2:]
          - img[:-2, :-2] - 2 * img[1:-1, :-2] - img[2:, :-2])
    gy = (img[2:, :-2] + 2 * img[2:, 1:-1] + img[2:, 2:]
          - img[:-2, :-2] - 2 * img[:-2, 1:-1] - img[:-2, 2:])
    out[1:-1, 1:-1] = np.minimum(np.abs(gx) + np.abs(gy), 255)
    return out


def save(name, image):
    """Write a .pgm file, a very simple grey image format."""
    OUTPUT.mkdir(exist_ok=True)
    with open(OUTPUT / name, "wb") as f:
        f.write(f"P5 {image.shape[1]} {image.shape[0]} 255\n".encode())
        f.write(image.clip(0, 255).astype(np.uint8).tobytes())


def timed(function, image):
    start = time.perf_counter()
    result = function(image)
    return time.perf_counter() - start, result


def main():
    size = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    small, large = make_image(200), make_image(size)

    t_loop, loop_result = timed(edges_python, small)
    t_small, small_result = timed(edges_numpy, small)
    assert np.allclose(loop_result, small_result, atol=0.01)
    print(f"200x200 image : python loops {t_loop:.4f}s, numpy {t_small:.4f}s")

    t_numpy, expected = timed(edges_numpy, large)
    print(f"\n{size}x{size} image\n  numpy    {t_numpy:.4f}s")
    for module_name in BACKENDS:
        name = module_name.removesuffix("_backend")
        try:
            backend = importlib.import_module(module_name)
            device = backend.prepare()    # compile first, so it is not timed
        except Exception as error:        # no package, no driver or no device
            reason = str(error).splitlines() or [""]
            print(f"  {name:<8} skipped: {type(error).__name__}: {reason[0]}")
            continue
        seconds, result = timed(backend.edges, large)
        assert np.allclose(result, expected, atol=0.01), f"{name} is wrong!"
        print(f"  {name:<8} {seconds:.4f}s ({t_numpy / seconds:.1f}x) on {device}")

    save("original.pgm", large)
    save("edges.pgm", expected)
    print(f"\nImages saved in {OUTPUT}")


if __name__ == "__main__":
    main()
