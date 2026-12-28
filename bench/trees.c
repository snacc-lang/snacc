#include <stdio.h>
#include <stdlib.h>
typedef struct Tree { struct Tree *left, *right; } Tree;
static Tree *grown(long depth) { Tree *t = malloc(sizeof *t); if (depth == 0) t->left = t->right = 0; else { t->left = grown(depth - 1); t->right = grown(depth - 1); } return t; }
static long count(Tree *t) { return t->left ? count(t->left) + count(t->right) + 1 : 1; }
static void gone(Tree *t) { if (t->left) { gone(t->left); gone(t->right); } free(t); }
int main(void) {
    long sum = 0;
    for (int i = 0; i < 60; i++) { Tree *t = grown(16); sum += count(t); gone(t); }
    printf("%ld\n", sum);
}
