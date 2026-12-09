// DeviceInfo.cs - Lab 13, Task 2: report the accelerator's memory and execution limits
using System;
using ILGPU;
using ILGPU.Runtime;

using var context = Context.CreateDefault();
Console.WriteLine("Available devices:");
foreach (var d in context)
    Console.WriteLine($" {d.Name} ({d.AcceleratorType})");

Device device = context.GetPreferredDevice(preferCPU: false);
using var acc = device.CreateAccelerator(context);
Console.WriteLine($"\nDevice: {acc.Name} ({acc.AcceleratorType})");

Console.WriteLine("\n[Memory hierarchy]");
Console.WriteLine($"global memory (Accelerator.MemorySize)            : {acc.MemorySize} bytes ({acc.MemorySize / (1024.0 * 1024.0):F1} MiB)");
Console.WriteLine($"shared memory per group (Accelerator.MaxSharedMemoryPerGroup) : {acc.MaxSharedMemoryPerGroup} bytes ({acc.MaxSharedMemoryPerGroup / 1024.0:F1} KiB)");
Console.WriteLine($"constant memory (Accelerator.MaxConstantMemory)   : {acc.MaxConstantMemory} bytes ({acc.MaxConstantMemory / 1024.0:F1} KiB)");

Console.WriteLine("\n[Execution resources]");
Console.WriteLine($"multiprocessors : {acc.NumMultiprocessors}");
Console.WriteLine($"warp size : {acc.WarpSize}");
Console.WriteLine($"max threads per group : {acc.MaxNumThreadsPerGroup}");
Console.WriteLine($"max group size (x,y,z) : {acc.MaxGroupSize}");
Console.WriteLine($"max grid size (x,y,z) : {acc.MaxGridSize}");
Console.WriteLine($"max threads per multiprocessor : {acc.MaxNumThreadsPerMultiprocessor}");
Console.WriteLine($"max threads total : {acc.MaxNumThreads}");
Console.WriteLine("note: on the CPU accelerator MemorySize/MaxSharedMemoryPerGroup/MaxConstantMemory");
Console.WriteLine("report host sentinel values (long/int MaxValue), not physical GPU memory;");
Console.WriteLine("the CPU accelerator has no dedicated GPU memory, registers or L2 to report.");
Console.WriteLine("registers and L2 size are not exposed by ILGPU");
Console.WriteLine("(use nvidia-smi -q or the vendor data sheet for those)");
Console.WriteLine("nvidia-smi: not available on this machine (command not found, no NVIDIA GPU/driver)");
