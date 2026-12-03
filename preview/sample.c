/* C preview for gloaming. */
#include <stdio.h>
#include <stdlib.h>

#define LIMIT 3
#define SQUARE(x) ((x) * (x))

typedef enum { CIRCLE, SQUARE_SHAPE } kind_t;

typedef struct point {
    int x;
    int y;
} point_t;

static const char *greeting = "hello\n";

static int area(const point_t *p) {
    return p->x * p->y;
}

int main(void) {
    point_t p = {.x = 2, .y = 3};
    int *buffer = malloc(sizeof(int) * LIMIT);
    if (buffer == NULL) {
        return 1;
    }
    for (int i = 0; i < LIMIT; i++) {
        buffer[i] = SQUARE(i) + area(&p);
    }
    printf("%s %d %d\n", greeting, buffer[LIMIT - 1], CIRCLE);
    free(buffer);
    return 0;
}
