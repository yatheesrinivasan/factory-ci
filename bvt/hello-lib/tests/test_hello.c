/* Minimal test harness: argv[1] selects the case, non-zero exit = failure. */
#include <stdio.h>
#include <string.h>

#include "hello/hello.h"

static int check(int ok, const char *what)
{
    if (!ok) {
        printf("FAILED: %s\n", what);
    }
    return ok ? 0 : 1;
}

int main(int argc, char **argv)
{
    int failures = 0;
    if (argc < 2) {
        return 2;
    }
    if (strcmp(argv[1], "add") == 0) {
        failures += check(hello_add(2, 3) == 5, "2 + 3 == 5");
        failures += check(hello_add(-4, 4) == 0, "-4 + 4 == 0");
    } else if (strcmp(argv[1], "clamp") == 0) {
        failures += check(hello_clamp(-5, 0, 10) == 0, "clamp below");
        failures += check(hello_clamp(15, 0, 10) == 10, "clamp above");
        failures += check(hello_clamp(7, 0, 10) == 7, "clamp inside");
    } else {
        return 2;
    }
    return failures == 0 ? 0 : 1;
}
