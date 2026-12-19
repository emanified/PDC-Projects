"""
PyOpenCL: the steps are context -> queue -> buffers -> program -> kernel.
The kernel is written in OpenCL C and runs once for every pixel.
"""
import numpy as np
import pyopencl as cl

KERNEL = """
__kernel void edges(__global const float *in, __global float *out) {
    int r = get_global_id(0), c = get_global_id(1);
    int rows = get_global_size(0), cols = get_global_size(1);
    int i = r * cols + c;
    if (r == 0 || c == 0 || r == rows - 1 || c == cols - 1) {
        out[i] = 0;
        return;
    }
    float gx = in[i-cols+1] + 2 * in[i+1] + in[i+cols+1]
             - in[i-cols-1] - 2 * in[i-1] - in[i+cols-1];
    float gy = in[i+cols-1] + 2 * in[i+cols] + in[i+cols+1]
             - in[i-cols-1] - 2 * in[i-cols] - in[i-cols+1];
    out[i] = fmin(fabs(gx) + fabs(gy), 255.0f);
}
"""
context = queue = kernel = None


def choose_device():
    """Prefer a GPU, otherwise take any OpenCL device."""
    devices = [d for p in cl.get_platforms() for d in p.get_devices()]
    if not devices:
        raise RuntimeError("no OpenCL device found")
    return next((d for d in devices if d.type & cl.device_type.GPU), devices[0])


def prepare():
    global context, queue, kernel
    device = choose_device()
    context = cl.Context([device])
    queue = cl.CommandQueue(context)
    kernel = cl.Kernel(cl.Program(context, KERNEL).build(), "edges")
    return f"{device.name.strip()} ({device.max_compute_units} compute units)"


def edges(img):
    flags = cl.mem_flags
    source = cl.Buffer(context, flags.READ_ONLY | flags.COPY_HOST_PTR, hostbuf=img)
    target = cl.Buffer(context, flags.WRITE_ONLY, img.nbytes)
    kernel(queue, img.shape, None, source, target)   # one work-item per pixel
    out = np.empty_like(img)
    cl.enqueue_copy(queue, out, target)              # device -> host
    return out
