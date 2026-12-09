// ThreadIndex.cs - Lab 13, Task 1: list every thread's global index (ILGPU)
using System;
using ILGPU;
using ILGPU.Runtime;

// Launch config: defaults 3 x 4; override with: dotnet run -c Release -- <blocks> <threads>
int Blocks = args.Length > 0 ? int.Parse(args[0]) : 3;
int Threads = args.Length > 1 ? int.Parse(args[1]) : 4;
int Total = Blocks * Threads;

using var context = Context.CreateDefault();
Device device = context.GetPreferredDevice(preferCPU: false);
using var accelerator = device.CreateAccelerator(context);
Console.WriteLine($"device: {accelerator.Name} ({accelerator.AcceleratorType})");
Console.WriteLine($"warp size: {accelerator.WarpSize}");
Console.WriteLine($"launch: {Blocks} blocks x {Threads} threads = {Total} threads");

// Each thread writes its own indices; the host prints them afterwards.
static void WhoAmI(ArrayView<int> blockOut, ArrayView<int> threadOut, ArrayView<int> globalOut)
{
    int gid = Grid.IdxX * Group.Dimension.X + Group.IdxX;
    blockOut[gid] = Grid.IdxX;
    threadOut[gid] = Group.IdxX;
    globalOut[gid] = gid;
}

var kernel = accelerator.LoadStreamKernel<ArrayView<int>, ArrayView<int>, ArrayView<int>>(WhoAmI);
using var bBuf = accelerator.Allocate1D<int>(Total);
using var tBuf = accelerator.Allocate1D<int>(Total);
using var gBuf = accelerator.Allocate1D<int>(Total);

kernel(new KernelConfig(Blocks, Threads), bBuf.View, tBuf.View, gBuf.View);
accelerator.Synchronize();

int[] b = bBuf.GetAsArray1D(), t = tBuf.GetAsArray1D(), g = gBuf.GetAsArray1D();
for (int i = 0; i < Total; i++)
{
    int warp = t[i] / accelerator.WarpSize;
    Console.WriteLine($"block {b[i]} thread {t[i]} -> global {g[i],2} (warp {warp})");
}
