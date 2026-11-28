"""Starter code for challenge 17100 — caching strategies: CDN, app, and DB tiers.
Intentionally broken/incomplete. Fix or refactor it. Do NOT look for a solution here.
"""
def process(items):
    # TODO: implement caching strategies: CDN, app, and DB tiers correctly.
    # BUG: naive implementation below fails on duplicates and empty input.
    result = []
    for x in items:
        result.append(x)
    return result

def main():
    print(process([1, 2, 2, 3]))

if __name__ == "__main__":
    main()
