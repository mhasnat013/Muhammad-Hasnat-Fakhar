// VecAdd.cs - Lab 13, Task 3: vector addition with explicit host-device transfers (ILGPU)
using System;
using System.Diagnostics;
using ILGPU;
using ILGPU.Runtime;

// optional first argument overrides the number of elements: dotnet run -c Release -- 1048576
int N = args.Length > 0 ? int.Parse(args[0]) : 1 << 24;
// NOTE (CPU accelerator limit): the sheet uses Threads = 256, but this machine has no
// NVIDIA GPU, so ILGPU runs on its CPU accelerator, whose MaxNumThreadsPerGroup is 16
// (see Task 2). Any launch with more than 16 threads per group throws
// "Not supported total group size. The total group size must be <= the number of
// available threads (16)". Threads is therefore 16 here - the maximum this accelerator
// allows. Kernel, timing and output format are otherwise exactly as in the sheet.
const int Threads = 16;

static void VecAdd(ArrayView<float> a, ArrayView<float> b, ArrayView<float> c)
{
    int i = Grid.GlobalIndex.X;
    if (i < c.Length) c[i] = a[i] + b[i];
}

var hostA = new float[N];
var hostB = new float[N];
var hostC = new float[N];
var reference = new float[N];
for (int i = 0; i < N; i++) { hostA[i] = i * 0.5f; hostB[i] = (N - i) * 0.25f; }

var sw = Stopwatch.StartNew();
for (int i = 0; i < N; i++) reference[i] = hostA[i] + hostB[i];
double cpuMs = sw.Elapsed.TotalMilliseconds;

using var context = Context.CreateDefault();
using var acc = context.GetPreferredDevice(preferCPU: false).CreateAccelerator(context);
Console.WriteLine($"device: {acc.Name} ({acc.AcceleratorType})");
var kernel = acc.LoadStreamKernel<ArrayView<float>, ArrayView<float>, ArrayView<float>>(VecAdd);

// H2D: allocate device buffers and copy hostA / hostB to the device
sw.Restart();
using var dA = acc.Allocate1D(hostA);
using var dB = acc.Allocate1D(hostB);
using var dC = acc.Allocate1D<float>(N);
acc.Synchronize();
double h2d = sw.Elapsed.TotalMilliseconds;

int blocks = (N + Threads - 1) / Threads;
// Kernel launch, timed separately
sw.Restart();
kernel(new KernelConfig(blocks, Threads), dA.View, dB.View, dC.View);
acc.Synchronize();
double ker = sw.Elapsed.TotalMilliseconds;

// D2H: copy dC back into hostC
sw.Restart();
float[] result = dC.GetAsArray1D();
Array.Copy(result, hostC, N);
acc.Synchronize();
double d2h = sw.Elapsed.TotalMilliseconds;

long bad = 0;
for (int i = 0; i < N; i++) if (Math.Abs(hostC[i] - reference[i]) > 1e-5f) bad++;

Console.WriteLine($"[vecadd] n={N} threads/block={Threads} blocks={blocks} " + $"correct={(bad == 0 ? "YES" : "NO")} (mismatches={bad})");
Console.WriteLine($" H2D : {h2d,8:F3} ms");
Console.WriteLine($" kernel : {ker,8:F3} ms");
Console.WriteLine($" D2H : {d2h,8:F3} ms");
Console.WriteLine($" CPU : {cpuMs,8:F3} ms");
Console.WriteLine($" GPU total (copies + kernel): {h2d + ker + d2h,8:F3} ms");
Console.WriteLine($" effective kernel bandwidth : {3.0 * N * 4 / (ker * 1e6):F1} GB/s");
