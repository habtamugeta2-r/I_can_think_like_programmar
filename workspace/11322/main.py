"""Starter code for challenge 11322 — compression: dictionary and delta encoding.
Intentionally broken/incomplete. Fix or refactor it. Do NOT look for a solution here.
"""
def process(items):
    # TODO: implement compression: dictionary and delta encoding correctly.
    # BUG: naive implementation below fails on duplicates and empty input.
    result = []
    for x in items:
        result.append(x)
    return result

def main():
    print(process([1, 2, 2, 3]))

if __name__ == "__main__":
    main()
