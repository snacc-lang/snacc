#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static long hash(const char *word) { long out = 7; for (; *word; word++) out = (out * 31 + *word) & 0xFFFFFF; return out; }
int main(void) {
    enum { slots = 65536 };
    static long heads[slots], after[1000000]; static char *words[1000000]; long size = 0, found = 0; char word[32];
    for (int i = 0; i < slots; i++) heads[i] = -1;
    for (long i = 0; i < 1000000; i++) {
        sprintf(word, "word%ld", i * 7 % 40000);
        long slot = hash(word) % slots, at = heads[slot];
        while (at >= 0 && strcmp(words[at], word)) at = after[at];
        if (at >= 0) found++; else { after[size] = heads[slot]; heads[slot] = size; words[size++] = strdup(word); }
    }
    printf("%ld %ld\n", found, size);
}
