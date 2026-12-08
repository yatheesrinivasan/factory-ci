#include "hello/hello.h"

int32_t hello_add(int32_t a, int32_t b)
{
    return a + b;
}

int32_t hello_clamp(int32_t value, int32_t lo, int32_t hi)
{
    int32_t result = value;
    if (value < lo) {
        result = lo;
    } else if (value > hi) {
        result = hi;
    } else {
        /* within range */
    }
    return result;
}
