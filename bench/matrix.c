#include <stdio.h>
#include <stdlib.h>
int main(void) {
    long size = 300, trace = 0, *a = malloc(size * size * 8), *b = malloc(size * size * 8), *c = malloc(size * size * 8);
    for (long i = 0; i < size * size; i++) { a[i] = i % 7; b[i] = i % 11; c[i] = 0; }
    for (long i = 0; i < size; i++) for (long j = 0; j < size; j++) {
        long sum = 0;
        for (long k = 0; k < size; k++) sum += a[i * size + k] * b[k * size + j];
        c[i * size + j] = sum;
    }
    for (long i = 0; i < size; i++) trace += c[i * size + i];
    printf("%ld\n", trace);
}
