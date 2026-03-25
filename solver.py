import itertools


def solve(puzzle):
    """
    Solve an alphametic puzzle e.g. 'SEND + MORE = MONEY'.
    Returns (result_dict, error_string).
    result_dict keys: mapping, nums, words, letters, leading
    """
    clean = puzzle.replace(" ", "").upper()

    if "=" not in clean or "+" not in clean:
        return None, "Invalid format. Use: WORD + WORD = WORD"

    left, right = clean.split("=")
    words   = left.split("+") + [right.strip()]
    letters = sorted(set("".join(words)))

    if len(letters) > 10:
        return None, "Too many unique letters (max 10)."

    leading = set(w[0] for w in words)

    for perm in itertools.permutations(range(10), len(letters)):
        mapping = dict(zip(letters, perm))

        if any(mapping[l] == 0 for l in leading):
            continue

        nums = [int("".join(str(mapping[c]) for c in w)) for w in words]

        if sum(nums[:-1]) == nums[-1]:
            return {
                "mapping": mapping,
                "nums":    nums,
                "words":   words,
                "letters": letters,
                "leading": list(leading),
            }, None

    return None, "No solution found."
