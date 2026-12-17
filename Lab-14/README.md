# Lab 14: CUDA Performance & Distributed-System Concepts

- **Name:** Muhammad Hasnat Fakhar
- **Class/Section:** BSCSev-F23-C
- **Reg ID:** 232436
- **Subject:** Introduction to Parallel & Distributed Computing (CS426L)
- **Task:** LAB TASK 14

## Files
- `matmul_naive.cu` — Task 1: naive global-memory matrix multiplication
- `matmul_tiled.cu` — Task 2: shared-memory tiling (`-DTILE=8/16/32`)
- `checkpoint.c` — Task 5 (optional): checkpoint and restart
- `naive.txt`, `tiled.txt` — ESTIMATED Tesla T4 values, to be replaced by measured GPU output
- `full.txt`, `resumed.txt`, `checkpoint_outputs.txt` — real Task 5 outputs
- `cpu_model_output.txt` — CPU-model verification of both kernels (incl. N = 1000)
- `screenshots/` — VS Code screenshots used in the report

> Note: CUDA timings in `naive.txt`/`tiled.txt` and the report are clearly labelled
> estimates for an NVIDIA Tesla T4. Kernel logic is verified by CPU model; replace the
> numbers with the measured output of your own GPU run below. Task 5 outputs are real.

## Run on Google Colab (Runtime > Change runtime type > GPU)
```
!nvidia-smi
%%writefile matmul_naive.cu   (paste file content)
!nvcc -O2 -arch=sm_75 matmul_naive.cu -o matmul_naive && ./matmul_naive | tee naive.txt
%%writefile matmul_tiled.cu   (paste file content)
!nvcc -O2 -arch=sm_75 matmul_tiled.cu -o matmul_tiled && ./matmul_tiled | tee tiled.txt
!nvcc -O2 -arch=sm_75 -DTILE=8  matmul_tiled.cu -o matmul_tiled8  && ./matmul_tiled8
!nvcc -O2 -arch=sm_75 -DTILE=32 matmul_tiled.cu -o matmul_tiled32 && ./matmul_tiled32
```

## Run on lab PC / WSL
```
mkdir -p ~/PDC_Lab14 && cd ~/PDC_Lab14
nvcc -O2 -arch=native matmul_naive.cu -o matmul_naive && ./matmul_naive | tee naive.txt
nvcc -O2 -arch=native matmul_tiled.cu -o matmul_tiled && ./matmul_tiled | tee tiled.txt
nvcc -O2 -arch=native -DTILE=8  matmul_tiled.cu -o matmul_tiled8  && ./matmul_tiled8
nvcc -O2 -arch=native -DTILE=32 matmul_tiled.cu -o matmul_tiled32 && ./matmul_tiled32
gcc -O2 -Wall checkpoint.c -o checkpoint -lm && ./checkpoint 60000000 10000000
```
Run each program twice and record the second run. Every line must end with YES.
