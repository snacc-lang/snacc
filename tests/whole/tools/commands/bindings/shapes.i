# 0 "shapes.h"
# 0 "<built-in>"
#define __BUILT_IN 1
# 1 "shapes.h"
#define SHAPES_H 
# 1 "/usr/include/other.h" 1 3
typedef unsigned long int size_t;
typedef long int __off_t;
typedef __off_t off_t;
typedef __builtin_va_list va_list;
struct timeval { long tv_sec; long tv_usec; };
extern int otherwise (int) __attribute__ ((__nothrow__));
# 4 "shapes.h" 2
typedef struct shapes_db shapes_db;
typedef unsigned int uInt;
typedef void *voidp;
typedef void (*shapes_free)(void *);
typedef int (*shapes_vlog)(const char *, ...);
typedef struct {
  double x, y;
} point_t;
struct shape {
  struct shape *next;
  const char *name;
  point_t at;
  shapes_free free;
  int (*area)(struct shape *, long);
  unsigned char in;
  _Bool isOpen;
};
struct row { int cells[4]; };
struct holds_row { struct row it; };
union either { int a; float b; };
struct flags { unsigned a : 1; };
#pragma pack(push, 1)
struct tight { char a; int b; };
#pragma pack(pop)
struct loose { char a; int b; };
struct wide { int a; } __attribute__((aligned(64)));
typedef char shapes_name[16];
typedef enum { SHAPES_OK, SHAPES_ERROR = -1, SHAPES_AGAIN = 1 << 4, SHAPES_NEXT } shapesCode;
enum { SHAPES_A = 'a', SHAPES_B = SHAPES_A + 1, SHAPES_SIZE = sizeof(int) };
#define SHAPES_VERSION "1.2" "\x41\"{"
#define SHAPES_FLAG 0x00000010
#define SHAPES_BOTH (SHAPES_FLAG | (1 << 3) | shapes_mask)
#define shapes_mask 2
#define SHAPES_ALL 0xFFFFFFFFu
#define SHAPES_MOST 0x7fffffffffffffffLL
#define SHAPES_LIMIT (~(unsigned long long)0)
#define SHAPES_LOW (-2147483647-1)
#define SHAPES_OCTAL 0755
#define SHAPES_HALF .5f
#define SHAPES_TINY (-1e-3)
#define SHAPES_AGAIN2 SHAPES_AGAIN
#define SHAPES_PICK (sizeof(int) == 4 ? 1 : 2)
#define SHAPES_STATIC ((shapes_free)0)
#define SHAPES_MAX(a,b) ((a) > (b) ? (a) : (b))
#define shapes_begin shapes_open
#define SHAPES_LOOP SHAPES_LOOP
extern __attribute__((visibility("default"))) shapesCode shapes_open(const char *path, shapes_db **db);
void shapes_close(shapes_db *);
int shapesCount(shapes_db *db, size_t in, long from, unsigned long to), shapes_two(void);
int shapes_each(shapes_db *db, int (*call)(void *given, const struct shape *it), void *given);
int shapes_find(shapes_db *db, int (*by)(point_t), shapes_free done);
int shapes_log(shapes_vlog to);
point_t (shapes_turn)(point_t p, float by, float m[2][2]);
void (*shapes_handler(int which))(int);
char *shapes_print(const char *form, ...) __attribute__((format(printf, 1, 2)));
long long shapes_long(struct timeval *at, off_t off, signed char c, short s, char16 d);
long long shapes_time(struct timeval *at, off_t off, signed char c, unsigned short s);
int shapes_old() __asm__("" "shapes_new");
int __shapes_two(void);
int shapes_vprint(const char *form, va_list all);
long double shapes_exact(double);
void shapes_put(struct row it);
void shapes_hide(shapes_db it);
static inline int shapes_twice(int n) { if (n) { return 2 * n; } return 0; }
extern inline int shapes_two(void) { return 2; }
extern const char *shapes_names[];
_Static_assert(sizeof(int) == 4, "int; {");
int __attribute__((ms_abi)) shapes_far(int);
struct mixed {
  int kind;
  union { long long whole; double real; void *at; };
  struct { short x; short y; } where;
  union { float one; float all[3]; } floats;
  int : 0;
  unsigned low : 4, high : 4;
  int : 3;
  __attribute__((aligned(16))) char edge;
  char rest[];
};
union bytes { struct { int a; char b; } pair; int n; };
union only { int a; };
enum tiny : unsigned char { TINY_ONE = 1 };
struct small { enum tiny t; _Alignas(8) char c; };
struct sized { unsigned long words[64 / sizeof (unsigned long int)]; char tail[_Alignof (long)]; };
struct unsure { char c[unknown_here]; };
extern int shapes_counter;
struct mixed *shapes_mixed(union bytes b, union only o, struct small s, struct sized *z, struct unsure *u);
union reals { float few[3]; double real; };
union flagged { int all; unsigned low : 3; };
struct unbounded { int n; char rest[0]; };
struct holds { struct unbounded last; };
void shapes_unions(union reals r, union flagged n);
void shapes_open_one(struct holds h);
