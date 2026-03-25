def explain(result):
    """
    Given a solved result dict, return a list of explanation steps.
    Each step is a dict: { "title": str, "lines": [str] }
    """
    mapping   = result["mapping"]
    nums      = result["nums"]
    words     = result["words"]
    leading   = set(result["leading"])

    add_words = words[:-1]
    ans_word  = words[-1]
    add_nums  = nums[:-1]
    ans_num   = nums[-1]
    col_w     = max(len(w) for w in words)
    steps     = []

    # 1 — What is an alphametic
    steps.append({
        "title": "What is an alphametic?",
        "lines": [
            "A puzzle where every letter stands for a unique digit (0–9).",
            "The arithmetic equation must hold true with those substitutions.",
        ],
    })

    # 2 — The puzzle
    puzzle_lines = [f"{w:>{col_w}}" for w in add_words]
    puzzle_lines.append("+ " + "─" * col_w)
    puzzle_lines.append(f"{ans_word:>{col_w}}")
    steps.append({"title": "The puzzle", "lines": puzzle_lines})

    # 3 — Rules
    leading_str = ", ".join(sorted(leading))
    steps.append({
        "title": "The rules",
        "lines": [
            "① Each letter → a unique digit from 0–9.",
            "② No two letters share the same digit.",
            f"③ Leading letters ({leading_str}) cannot be 0.",
        ],
    })

    # 4 — How the solver works
    all_letters = sorted(mapping.keys())
    steps.append({
        "title": "How the solver finds the answer",
        "lines": [
            f"There are {len(all_letters)} unique letters: {', '.join(all_letters)}.",
            "The solver tries every possible digit assignment (permutation).",
            "It skips any where a leading letter would be 0.",
            "It stops as soon as the addition checks out.",
        ],
    })

    # 5 — Winning assignment
    assign_lines = []
    for k in sorted(mapping):
        note = "  ← leading, cannot be 0" if k in leading else ""
        assign_lines.append(f"{k} = {mapping[k]}{note}")
    steps.append({"title": "The winning assignment", "lines": assign_lines})

    # 6 — Substitution
    sub_lines = []
    for w, n in zip(words[:-1], nums[:-1]):
        digit_str = "".join(str(mapping[c]) for c in w)
        sub_lines.append(f"{w:>{col_w}}  →  {digit_str:>{col_w}}  (= {n})")
    digit_str = "".join(str(mapping[c]) for c in ans_word)
    sub_lines.append(f"{ans_word:>{col_w}}  →  {digit_str:>{col_w}}  (= {ans_num})")
    steps.append({"title": "Substituting letters with digits", "lines": sub_lines})

    # 7 — Column addition
    max_len    = max(len(str(n)) for n in nums)
    padded     = [str(n).zfill(max_len) for n in add_nums]
    col_lines  = []
    carry      = 0
    for col in range(max_len - 1, -1, -1):
        digits    = [int(s[col]) for s in padded]
        total     = sum(digits) + carry
        result_d  = total % 10
        new_carry = total // 10
        pos       = max_len - col
        expr      = " + ".join(str(d) for d in digits)
        if carry:
            expr += f" + {carry} (carry)"
        carry_note = f"  → carry {new_carry}" if new_carry else ""
        col_lines.append(f"Col {pos}: {expr} = {total}  → write {result_d}{carry_note}")
        carry = new_carry
    steps.append({"title": "Column-by-column addition (right → left)", "lines": col_lines})

    # 8 — Verification
    lhs = " + ".join(str(n) for n in add_nums)
    steps.append({
        "title": "Final verification",
        "lines": [
            f"{lhs} = {ans_num}",
            "✓ The equation holds — this is the correct solution.",
        ],
    })

    return steps
