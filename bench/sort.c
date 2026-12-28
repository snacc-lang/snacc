#include <stdio.h>
#include <stdlib.h>
static void sort(long *xs, long from, long to) {
    if (to - from < 2) return;
    long middle = xs[(from + to) / 2], low = from, high = to - 1;
    while (low <= high) {
        while (xs[low] < middle) low++;
        while (xs[high] > middle) high--;
        if (low <= high) { long kept = xs[low]; xs[low] = xs[high]; xs[high] = kept; low++; high--; }
    }
    sort(xs, from, high + 1); sort(xs, low, to);
}
int main(void) {
    long size = 3000000, seed = 42, sum = 0, *xs = malloc(size * sizeof *xs);
    for (long i = 0; i < size; i++) xs[i] = seed = (seed * 1103515245 + 12345) % 2147483648;
    sort(xs, 0, size);
    for (long i = 0; i < size; i++) sum = (sum * 31 + xs[i]) % 1000000007;
    printf("%ld\n", sum);
}
