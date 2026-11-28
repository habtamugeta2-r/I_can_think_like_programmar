#include <stdio.h>
#include <stdlib.h>
// Starter code for challenge 11556 — serialization: binary, JSON, and schema evolution. Intentionally broken.
int process(int *items, int n) {
    // TODO: implement correctly. BUG: off-by-one and no bounds check.
    int sum = 0;
    for (int i = 0; i <= n; i++) { sum += items[i]; }
    return sum;
}
int main(void) {
    int a[] = {1, 2, 3};
    printf("%d\n", process(a, 3));
    return 0;
}
