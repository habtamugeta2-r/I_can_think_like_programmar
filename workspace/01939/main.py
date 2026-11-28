"""Starter code for challenge 01939 — input sanitization and boundary checks.
Intentionally broken/incomplete. Fix or refactor it. Do NOT look for a solution here.
"""
def process(items):
    # TODO: implement input sanitization and boundary checks correctly.
    # BUG: naive implementation below fails on duplicates and empty input.
    result = []
    for x in items:
        result.append(x)
    return result

def main():
    print(process([1, 2, 2, 3]))

if __name__ == "__main__":
    main()
