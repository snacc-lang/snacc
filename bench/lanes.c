#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>

// The same with one number at a time, where the floats are added in the same order.
enum { count = 65536, rounds = 2000 };

static float product(const float *a, const float *b) {
    float sum[16] = {0};
    for (int i = 0; i + 16 <= count; i += 16) for (int k = 0; k < 16; k++) sum[k] += a[i + k] * b[i + k];
    for (int half = 8; half > 0; half /= 2) for (int k = 0; k < half; k++) sum[k] += sum[k + half];
    return sum[0];
}
static uint32_t below(const uint32_t *all, uint32_t limit) {
    uint32_t sum = 0;
    for (int i = 0; i < count; i++) sum += all[i] < limit;
    return sum;
}
static int32_t reach(const int32_t *all) {
    int32_t least = INT32_MAX, most = INT32_MIN;
    for (int i = 0; i < count; i++) {
        if (all[i] < least) least = all[i];
        if (all[i] > most) most = all[i];
    }
    return (int32_t)((uint32_t)most - (uint32_t)least);
}
static uint32_t hash(const uint32_t *all, uint32_t seed) {
    uint32_t state[16], sum = 0;
    for (int k = 0; k < 16; k++) state[k] = seed;
    for (int i = 0; i + 16 <= count; i += 16) for (int k = 0; k < 16; k++) {
        uint32_t x = (state[k] ^ all[i + k]) * 2654435761u;
        state[k] = x ^ (x >> 15);
    }
    for (int k = 0; k < 16; k++) sum += state[k];
    return sum;
}
int main(void) {
    float *floats = malloc(count * sizeof *floats);
    uint32_t *plain = malloc(count * sizeof *plain);
    int32_t *whole = malloc(count * sizeof *whole);
    uint32_t next = 1;
    for (int i = 0; i < count; i++) {
        next = next * 1664525u + 1013904223u;
        floats[i] = (float)(next % 16);
        plain[i] = next;
        whole[i] = (int32_t)next;
    }
    double products = 0;
    uint32_t few = 0, far = 0, hashes = 0;
    for (uint32_t r = 0; r < rounds; r++) {
        products += product(floats, floats);
        few += below(plain, r * 1000000u);
        far += (uint32_t)reach(whole);
        hashes += hash(plain, r);
    }
    printf("%.1f %u %d %u\n", products, few, (int32_t)far, hashes);
}
