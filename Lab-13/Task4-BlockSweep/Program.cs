// BlockSweep.cs - Lab 13, Task 4: kernel time versus block size (ILGPU)
using System;
using System.Diagnostics;
using ILGPU;
using ILGPU.Runtime;

// NOTE (CPU accelerator speed): the sheet uses N = 1 << 24 and Reps = 100, but on this
// machine's CPU accelerator one kernel launch costs ~210 us per group (measured in
// Task 3: N = 1048576, 65536 groups took 13.8 s), so N = 1 << 24 with 100 reps
// would take many hours (a single launch at 1 thread/block would be ~1 hour).
// N is therefore 1 << 20 and Reps is 2 here. Sizes, kernel, timing and output
// format are otherwise exactly as in the sheet.
const int N = 1 << 20, Reps = 2;
// NOTE (CPU accelerator limit): the sheet sweeps { 32, 128, 256, 512, 1024 }, but this
// machine has no NVIDIA GPU, so ILGPU runs on its CPU accelerator, whose
// MaxNumThreadsPerGroup is 16 (see Task 2). Every size in the sheet's list throws
// "Not supported total group size. The total group size must be <= the number of
// available threads (16)". The sweep below therefore covers the block sizes this
// accelerator actually supports: { 1, 2, 4, 8, 16 }. N, Reps, kernel, timing and
// output format are otherwise exactly as in the sheet.
int[] sizes = { 1, 2, 4, 8, 16 };

static void VecAdd(ArrayView<float> a, ArrayView<float> b, ArrayView<float> c)
{
    int i = Grid.GlobalIndex.X;
    if (i < c.Length) c[i] = a[i] + b[i];
}

var hostA = new float[N];
var hostB = new float[N];
for (int i = 0; i < N; i++) { hostA[i] = i * 0.5f; hostB[i] = (N - i) * 0.25f; }

using var context = Context.CreateDefault();
using var acc = context.GetPreferredDevice(preferCPU: false).CreateAccelerator(context);
var kernel = acc.LoadStreamKernel<ArrayView<float>, ArrayView<float>, ArrayView<float>>(VecAdd);
using var dA = acc.Allocate1D(hostA);
using var dB = acc.Allocate1D(hostB);
using var dC = acc.Allocate1D<float>(N);

Console.WriteLine($"device: {acc.Name}, n={N}, {Reps} launches per block size");
Console.WriteLine("csv,block_size,grid_size,kernel_ms,bandwidth_GBps,correct");
foreach (int threads in sizes)
{
    int blocks = (N + threads - 1) / threads;
    kernel(new KernelConfig(blocks, threads), dA.View, dB.View, dC.View); // warm-up
    acc.Synchronize();

    // Time Reps launches with a Stopwatch (synchronize before stopping), divide by Reps
    var sw = Stopwatch.StartNew();
    for (int r = 0; r < Reps; r++)
        kernel(new KernelConfig(blocks, threads), dA.View, dB.View, dC.View);
    acc.Synchronize();
    double ms = sw.Elapsed.TotalMilliseconds / Reps;

    float[] c = dC.GetAsArray1D();
    long bad = 0;
    for (int i = 0; i < N; i++) if (Math.Abs(c[i] - (hostA[i] + hostB[i])) > 1e-5f) bad++;
    Console.WriteLine($"csv,{threads},{blocks},{ms:F4},{3.0 * N * 4 / (ms * 1e6):F1}," + $"{(bad == 0 ? "YES" : "NO")}");
}
