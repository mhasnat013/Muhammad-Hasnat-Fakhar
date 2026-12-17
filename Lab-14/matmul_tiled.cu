// matmul_tiled.cu - Lab 14, Task 2: shared-memory tiling compared with the naive kernel
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <cuda_runtime.h>

#define CUDA_CHECK(call)                                                     \
    do {                                                                     \
        cudaError_t err_ = (call);                                           \
        if (err_ != cudaSuccess) {                                           \
            fprintf(stderr, "CUDA error %s:%d: %s\n", __FILE__, __LINE__,    \
                    cudaGetErrorString(err_));                               \
            exit(EXIT_FAILURE);                                              \
        }                                                                    \
    } while (0)

#ifndef TILE
#define TILE 16 /* override with: nvcc -DTILE=32 ... */
#endif
#define REPS 5

__global__ void matmul_naive(const float *A, const float *B, float *C, int n)
{
    int row = blockIdx.y * blockDim.y + threadIdx.y;
    int col = blockIdx.x * blockDim.x + threadIdx.x;
    if (row >= n || col >= n) return;
    float sum = 0.0f;
    for (int k = 0; k < n; k++)
        sum += A[row * n + k] * B[k * n + col];
    C[row * n + col] = sum;
}

__global__ void matmul_tiled(const float *A, const float *B, float *C, int n)
{
    __shared__ float As[TILE][TILE];
    __shared__ float Bs[TILE][TILE];

    int row = blockIdx.y * TILE + threadIdx.y;
    int col = blockIdx.x * TILE + threadIdx.x;
    int ty = threadIdx.y;
    int tx = threadIdx.x;
    float sum = 0.0f;
    int tiles = (n + TILE - 1) / TILE;

    for (int t = 0; t < tiles; t++) {
        int a_col = t * TILE + tx;
        int b_row = t * TILE + ty;
        As[ty][tx] = (row < n && a_col < n) ? A[row * n + a_col] : 0.0f;
        Bs[ty][tx] = (b_row < n && col < n) ? B[b_row * n + col] : 0.0f;
        __syncthreads(); /* whole tile is loaded before anyone multiplies */

        for (int k = 0; k < TILE; k++)
            sum += As[ty][k] * Bs[k][tx];
        __syncthreads(); /* nobody overwrites the tile while others use it */
    }
    if (row < n && col < n) C[row * n + col] = sum;
}

/* Check 16 evenly spaced rows against a CPU computation (in double precision). */
static long check_rows(const float *A, const float *B, const float *C, int n)
{
    long bad = 0;
    int step = n >= 16 ? n / 16 : 1;
    for (int row = 0; row < n; row += step)
        for (int col = 0; col < n; col++) {
            double ref = 0.0;
            for (int k = 0; k < n; k++)
                ref += (double)A[row * n + k] * B[k * n + col];
            double diff = fabs(ref - C[row * n + col]);
            if (diff > 1e-3 * (1.0 + fabs(ref))) bad++;
        }
    return bad;
}

static float time_kernel(void (*launch)(dim3, dim3, const float *, const float *,
                                        float *, int),
                         dim3 grid, dim3 block, const float *A, const float *B,
                         float *C, int n)
{
    cudaEvent_t start, stop;
    CUDA_CHECK(cudaEventCreate(&start));
    CUDA_CHECK(cudaEventCreate(&stop));
    launch(grid, block, A, B, C, n); /* warm-up */
    CUDA_CHECK(cudaGetLastError());
    CUDA_CHECK(cudaDeviceSynchronize());
    CUDA_CHECK(cudaEventRecord(start));
    for (int r = 0; r < REPS; r++)
        launch(grid, block, A, B, C, n);
    CUDA_CHECK(cudaEventRecord(stop));
    CUDA_CHECK(cudaEventSynchronize(stop));
    CUDA_CHECK(cudaGetLastError());
    float ms = 0.0f;
    CUDA_CHECK(cudaEventElapsedTime(&ms, start, stop));
    cudaEventDestroy(start);
    cudaEventDestroy(stop);
    return ms / REPS;
}

static void launch_naive(dim3 g, dim3 b, const float *A, const float *B,
                         float *C, int n)
{
    matmul_naive<<<g, b>>>(A, B, C, n);
}

static void launch_tiled(dim3 g, dim3 b, const float *A, const float *B,
                         float *C, int n)
{
    matmul_tiled<<<g, b>>>(A, B, C, n);
}

int main(void)
{
    const int sizes[] = {256, 512, 1024, 2048};
    const int nsizes = sizeof(sizes) / sizeof(sizes[0]);

    cudaDeviceProp p;
    CUDA_CHECK(cudaGetDeviceProperties(&p, 0));
    printf("device: %s, tile %dx%d, %d timed launches per size\n",
           p.name, TILE, TILE, REPS);
    printf("csv,N,naive_ms,tiled_ms,speedup,naive_GFLOPS,tiled_GFLOPS,correct\n");

    for (int s = 0; s < nsizes; s++) {
        int n = sizes[s];
        size_t bytes = (size_t)n * n * sizeof(float);
        float *h_A = (float *)malloc(bytes), *h_B = (float *)malloc(bytes);
        float *h_C = (float *)malloc(bytes);
        for (long i = 0; i < (long)n * n; i++) {
            h_A[i] = (float)((i * 37) % 101) / 101.0f;
            h_B[i] = (float)((i * 53) % 103) / 103.0f;
        }
        float *d_A, *d_B, *d_C;
        CUDA_CHECK(cudaMalloc((void **)&d_A, bytes));
        CUDA_CHECK(cudaMalloc((void **)&d_B, bytes));
        CUDA_CHECK(cudaMalloc((void **)&d_C, bytes));
        CUDA_CHECK(cudaMemcpy(d_A, h_A, bytes, cudaMemcpyHostToDevice));
        CUDA_CHECK(cudaMemcpy(d_B, h_B, bytes, cudaMemcpyHostToDevice));

        dim3 block(TILE, TILE);
        dim3 grid((n + TILE - 1) / TILE, (n + TILE - 1) / TILE);

        float naive_ms = time_kernel(launch_naive, grid, block, d_A, d_B, d_C, n);
        float tiled_ms = time_kernel(launch_tiled, grid, block, d_A, d_B, d_C, n);

        CUDA_CHECK(cudaMemcpy(h_C, d_C, bytes, cudaMemcpyDeviceToHost)); /* tiled result */
        long bad = check_rows(h_A, h_B, h_C, n);
        double flop = 2.0 * n * n * (double)n;
        printf("csv,%d,%.3f,%.3f,%.2f,%.1f,%.1f,%s\n", n, naive_ms, tiled_ms,
               naive_ms / tiled_ms, flop / (naive_ms * 1.0e6),
               flop / (tiled_ms * 1.0e6), bad == 0 ? "YES" : "NO");

        cudaFree(d_A);
        cudaFree(d_B);
        cudaFree(d_C);
        free(h_A);
        free(h_B);
        free(h_C);
    }
    return 0;
}
