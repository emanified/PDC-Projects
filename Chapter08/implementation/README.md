# Image Filter

Chapter 8 project on heterogeneous computing. It finds the edges in an image
with a Sobel filter. Every pixel gets the same calculation, so it is a good job
for a GPU. The filter is written a few times for different hardware and the
times are compared.

```powershell
pip install -r requirements.txt
python image_filter.py
python image_filter.py 5000
```

- `numba_backend.py`: compiled loops on all CPU cores
- `opencl_backend.py`: PyOpenCL, works on Intel, AMD and NVIDIA
- `cuda_backend.py`: PyCUDA, NVIDIA only

If one of them can't run on the computer it is skipped. The images are saved in
`output` as `.pgm` files.

## Times

| | 2000 x 2000 | 5000 x 5000 |
|---|---|---|
| NumPy | 0.129 s | 0.794 s |
| Numba (8 threads) | 0.009 s | 0.060 s |
| OpenCL (Intel UHD 620) | 0.023 s | 0.186 s |

The GPU is faster than NumPy but slower than Numba. It is a small laptop GPU,
and the image has to be copied there and back.

The CUDA version has not been tested, since this laptop has no NVIDIA GPU. The
other versions are checked against the NumPy result.
