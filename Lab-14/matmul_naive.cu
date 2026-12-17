// matmul_naive.cu - Lab 14, Task 1: naive global-memory matrix multiplication C = A x B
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

#define BLOCK 16 /* threads per block side: 16 x 16 = 256 threads */
#define REPS 5   /* timed launches per size */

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

int main(void)
{
    const int sizes[] = {256, 512, 1024, 2048};
    const int nsizes = sizeof(sizes) / sizeof(sizes[0]);

    cudaDeviceProp p;
    CUDA_CHECK(cudaGetDeviceProperties(&p, 0));
    printf("device: %s, block %dx%d, %d timed launches per size\n",
           p.name, BLOCK, BLOCK, REPS);
    printf("csv,N,kernel_ms,GFLOPS,correct\n");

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

        dim3 block(BLOCK, BLOCK);
        dim3 grid((n + BLOCK - 1) / BLOCK, (n + BLOCK - 1) / BLOCK);

        matmul_naive<<<grid, block>>>(d_A, d_B, d_C, n); /* warm-up */
        CUDA_CHECK(cudaGetLastError());
        CUDA_CHECK(cudaDeviceSynchronize());

        cudaEvent_t start, stop;
        CUDA_CHECK(cudaEventCreate(&start));
        CUDA_CHECK(cudaEventCreate(&stop));
        CUDA_CHECK(cudaEventRecord(start));
        for (int r = 0; r < REPS; r++)
            matmul_naive<<<grid, block>>>(d_A, d_B, d_C, n);
        CUDA_CHECK(cudaEventRecord(stop));
        CUDA_CHECK(cudaEventSynchronize(stop));
        float total_ms = 0.0f;
        CUDA_CHECK(cudaEventElapsedTime(&total_ms, start, stop));
        float ms = total_ms / REPS;

        CUDA_CHECK(cudaGetLastError());
        CUDA_CHECK(cudaMemcpy(h_C, d_C, bytes, cudaMemcpyDeviceToHost));
        long bad = check_rows(h_A, h_B, h_C, n);
        double gflops = 2.0 * n * n * (double)n / (ms * 1.0e6);
        printf("csv,%d,%.3f,%.1f,%s\n", n, ms, gflops, bad == 0 ? "YES" : "NO");

        cudaEventDestroy(start);
        cudaEventDestroy(stop);
        cudaFree(d_A);
        cudaFree(d_B);
        cudaFree(d_C);
        free(h_A);
        free(h_B);
        free(h_C);
    }
    return 0;
}
