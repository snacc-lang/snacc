#include <stdio.h>
#include <stdlib.h>
int main(void) {
    long size = 20000000, count = 0;
    char *composite = calloc(size, 1);
    for (long i = 2; i < size; i++) if (!composite[i]) { count++; for (long j = i * i; j < size; j += i) composite[j] = 1; }
    printf("%ld\n", count);
}
