// checkpoint.c - Lab 14, optional Task 5: checkpoint and restart of a long loop
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <unistd.h>
#include <stddef.h>

#define MAGIC 0x43504b54u /* "CPKT" */
#define FILE_FINAL "state.ckpt"
#define FILE_TEMP "state.tmp"

typedef struct {
    unsigned magic;
    long iter;     /* next iteration to run */
    double acc;    /* the computation's state */
    unsigned check; /* simple checksum of the fields above */
} State;

static unsigned checksum(const State *s)
{
    const unsigned char *b = (const unsigned char *)s;
    unsigned h = 2166136261u;
    for (size_t i = 0; i < offsetof(State, check); i++)
        h = (h ^ b[i]) * 16777619u;
    return h;
}

static int load(State *s)
{
    FILE *f = fopen(FILE_FINAL, "rb");
    if (!f) return 0;
    int ok = fread(s, sizeof *s, 1, f) == 1 && s->magic == MAGIC &&
             s->check == checksum(s);
    fclose(f);
    return ok;
}

static void save(const State *in)
{
    State s = *in;
    s.magic = MAGIC;
    s.check = checksum(&s);

    /* Write to a temporary file, force it to disk, then rename it over the
       checkpoint file. The rename is atomic, so state.ckpt is always either
       the old complete checkpoint or the new complete one. */
    FILE *f = fopen(FILE_TEMP, "wb");
    if (!f) { perror(FILE_TEMP); exit(EXIT_FAILURE); }
    if (fwrite(&s, sizeof s, 1, f) != 1) { perror("fwrite"); exit(EXIT_FAILURE); }
    if (fflush(f) != 0) { perror("fflush"); exit(EXIT_FAILURE); }
    if (fsync(fileno(f)) != 0) { perror("fsync"); exit(EXIT_FAILURE); }
    if (fclose(f) != 0) { perror("fclose"); exit(EXIT_FAILURE); }
    if (rename(FILE_TEMP, FILE_FINAL) != 0) { perror("rename"); exit(EXIT_FAILURE); }
}

int main(int argc, char **argv)
{
    long total = argc > 1 ? atol(argv[1]) : 200000000L;
    long every = argc > 2 ? atol(argv[2]) : 20000000L;
    int sleep_ms = argc > 3 ? atoi(argv[3]) : 0;

    State s = {MAGIC, 0, 0.0, 0};
    State saved;
    if (load(&saved) && saved.iter > 0 && saved.iter < total) {
        s = saved;
        printf("resuming from iteration %ld\n", s.iter);
    } else {
        printf("starting from iteration 0\n");
    }
    fflush(stdout);

    for (long i = s.iter; i < total; i++) {
        s.acc += sin(i * 1.0e-6) / (1.0 + (i % 7));
        s.iter = i + 1;
        if (s.iter % every == 0 && s.iter < total) {
            save(&s);
            printf("checkpoint at iteration %ld\n", s.iter);
            fflush(stdout);
            if (sleep_ms) usleep(sleep_ms * 1000);
        }
    }
    printf("done: iterations=%ld result=%.12f\n", s.iter, s.acc);
    remove(FILE_FINAL);
    return 0;
}
