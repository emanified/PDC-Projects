"""
PyCUDA: needs an NVIDIA GPU and the CUDA toolkit.
Shows the memory steps: allocate on the GPU, copy in, run, copy out, free.
"""
import numpy as np
import pycuda.driver as cuda
from pycuda.compiler import SourceModule

KERNEL = """
__global__ void edges(const float *in, float *out, int rows, int cols) {
    int c = blockIdx.x * blockDim.x + threadIdx.x;
    int r = blockIdx.y * blockDim.y + threadIdx.y;
    if (r >= rows || c >= cols) return;
    int i = r * cols + c;
    if (r == 0 || c == 0 || r == rows - 1 || c == cols - 1) {
        out[i] = 0;
        return;
    }
    float gx = in[i-cols+1] + 2 * in[i+1] + in[i+cols+1]
             - in[i-cols-1] - 2 * in[i-1] - in[i+cols-1];
    float gy = in[i+cols-1] + 2 * in[i+cols] + in[i+cols+1]
             - in[i-cols-1] - 2 * in[i-cols] - in[i-cols+1];
    out[i] = fminf(fabsf(gx) + fabsf(gy), 255.0f);
}
"""
BLOCK = 16                  # threads are started in blocks of 16 x 16
kernel = None


def prepare():
    global kernel
    import pycuda.autoinit  # noqa: F401  (creates the GPU context)
    kernel = SourceModule(KERNEL).get_function("edges")
    return cuda.Context.get_device().name()


def edges(img):
    rows, cols = img.shape
    source = cuda.mem_alloc(img.nbytes)
    target = cuda.mem_alloc(img.nbytes)
    cuda.memcpy_htod(source, img)                    # host -> device
    grid = (-(-cols // BLOCK), -(-rows // BLOCK))    # rounded up
    kernel(source, target, np.int32(rows), np.int32(cols),
           block=(BLOCK, BLOCK, 1), grid=grid)
    out = np.empty_like(img)
    cuda.memcpy_dtoh(out, target)                    # device -> host
    source.free()
    target.free()
    return out
