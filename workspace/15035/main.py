"""Starter code for challenge 15035 — TLS configuration and certificate pinning.
Intentionally broken/incomplete. Fix or refactor it. Do NOT look for a solution here.
"""
def process(items):
    # TODO: implement TLS configuration and certificate pinning correctly.
    # BUG: naive implementation below fails on duplicates and empty input.
    result = []
    for x in items:
        result.append(x)
    return result

def main():
    print(process([1, 2, 2, 3]))

if __name__ == "__main__":
    main()
