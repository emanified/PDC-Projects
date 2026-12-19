# Image Filter Lab

A heterogeneous computing project for Chapter 8. It finds the edges in an image
with the Sobel filter. The same calculation is done for every pixel, so it
suits a GPU. The same filter is written for several kinds of hardware, and the
results and times are compared.

## Chapter 8 concepts used

| Concept | Where it appears |
|---|---|
| Host and device | the CPU prepares the image, the device runs the filter |
| PyOpenCL | `opencl_backend.py`: context, queue, buffers, program, kernel |
| Choosing a device | `choose_device()` prefers a GPU |
| PyCUDA | `cuda_backend.py`: kernel with blocks and grid |
| GPU memory management | `mem_alloc`, `memcpy_htod`, `memcpy_dtoh`, `free` |
| Numba | `numba_backend.py`: compiled loops on all CPU cores |

In the book Numba is also used for CUDA. Here it runs on the CPU, so it works
without an NVIDIA GPU.

## Run

```powershell
pip install -r requirements.txt
python image_filter.py
python image_filter.py 5000
```

OpenCL needs the normal graphics driver. A backend that is not available is
skipped, and the reason is printed. The images are saved in `output` as `.pgm`
files.

## Results

One run each, on an Intel laptop:

| Backend | 2000 x 2000 | 5000 x 5000 |
|---|---|---|
| NumPy | 0.129 s | 0.794 s |
| Numba, 8 CPU threads | 0.009 s | 0.060 s |
| OpenCL, Intel UHD Graphics 620 | 0.023 s | 0.186 s |
| CUDA | not run | not run |

The GPU beats NumPy but not Numba. The OpenCL time includes copying the image
to the device and back, and this is a small integrated GPU.

**PyCUDA was not tested.** It needs an NVIDIA GPU and the CUDA toolkit, which
this computer does not have. To try it on one that does: `pip install pycuda`.

## How it is verified

Every backend that runs must give the same image as the NumPy version.
