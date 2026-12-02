using System;
using System.Diagnostics;
using System.Threading;
using System.Threading.Tasks;

class PerfBench
{
    const int Width = 1200;
    const int BaseRows = 400; // rows of the image at scale 1
    const int MaxIt = 1000;
    const long SerialSteps = 12_000_000; // length of the serial setup phase
    const int Reps = 5;
    static long sink; // stops the setup being optimized away

    static long ComputeRow(int py, int rows, int[] dst)
    {
        long total = 0;
        double ci = -1.2 + py * 2.4 / rows;
        for (int px = 0; px < Width; px++)
        {
            double cr = -2.2 + px * 3.2 / Width, zr = 0, zi = 0;
            int it = 0;
            while (it < MaxIt && zr * zr + zi * zi <= 4.0)
            {
                double t = zr * zr - zi * zi + cr;
                zi = 2.0 * zr * zi + ci;
                zr = t;
                it++;
            }
            dst[px] = it;
            total += it;
        }
        return total;
    }

    // usage: dotnet run --no-build -c Release -- [degree] [scale]
    static void Main(string[] args)
    {
        int degree = args.Length > 0 ? int.Parse(args[0]) : Environment.ProcessorCount;
        int scale = args.Length > 1 ? int.Parse(args[1]) : 1;
        int rows = BaseRows * scale;

        ParallelOptions options = new ParallelOptions { MaxDegreeOfParallelism = degree };
        int[][] image = new int[rows][];
        for (int y = 0; y < rows; y++) image[y] = new int[Width];
        long[] rowsum = new long[rows];
        int[] check = new int[Width];

        double bestTotal = double.MaxValue, bestSerial = 0, bestParallel = 0;
        long checksum = 0;
        bool ok = true;

        for (int rep = 0; rep < Reps; rep++) // the first repetition warms up the JIT
        {
            Stopwatch sw = Stopwatch.StartNew();

            // ---- phase 1: serial setup ----
            ulong x = 12345;
            for (long i = 0; i < SerialSteps; i++)
                x = unchecked(x * 6364136223846793005UL + 1442695040888963407UL);
            Volatile.Write(ref sink, (long)x);
            double t1 = sw.Elapsed.TotalMilliseconds;

            // ---- phase 2: parallel computation ----
            Parallel.For(0, rows, options, py => 
            {
                rowsum[py] = ComputeRow(py, rows, image[py]); 
            });
            double t2 = sw.Elapsed.TotalMilliseconds;

            // ---- phase 3: serial finish ----
            long sum = 0;
            for (int py = 0; py < rows; py++) sum += rowsum[py];
            double t3 = sw.Elapsed.TotalMilliseconds;

            checksum = sum;
            for (int py = 0; py < rows; py += 16) // verify a sample of rows sequentially
                if (ComputeRow(py, rows, check) != rowsum[py]) ok = false;

            if (t3 < bestTotal)
            {
                bestTotal = t3;
                bestSerial = t1 + (t3 - t2);
                bestParallel = t2 - t1;
            }
        }

        string okText = ok ? "YES" : "NO";
        Console.WriteLine($"[perf] threads={degree} scale={scale} rows={rows} " +
                          $"total={bestTotal:F1} serial={bestSerial:F1} " +
                          $"parallel={bestParallel:F1} checksum={checksum} " +
                          $"correct={okText}");
        Console.WriteLine($"csv,{degree},{scale},{bestTotal:F2},{bestSerial:F2},{bestParallel:F2}");
    }
}