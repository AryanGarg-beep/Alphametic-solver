import itertools
import tkinter as tk
from tkinter import ttk, messagebox
import threading


# ─────────────────────────────────────────────
#  Core Solver
# ─────────────────────────────────────────────
def solve_puzzle(puzzle, on_progress=None, on_done=None):
    puzzle_clean = puzzle.replace(" ", "").upper()

    if "=" not in puzzle_clean or "+" not in puzzle_clean:
        if on_done:
            on_done(None, "Invalid format. Use: WORD + WORD = WORD")
        return

    left, right = puzzle_clean.split("=")
    words = left.split("+") + [right.strip()]
    letters = sorted(set("".join(words)))

    if len(letters) > 10:
        if on_done:
            on_done(None, "Too many unique letters (max 10).")
        return

    leading = set(word[0] for word in words)
    total = 1
    for i in range(len(letters)):
        total *= 10 - i
    checked = 0

    for perm in itertools.permutations(range(10), len(letters)):
        mapping = dict(zip(letters, perm))
        checked += 1

        if on_progress and checked % 50000 == 0:
            on_progress(checked, total)

        if any(mapping[l] == 0 for l in leading):
            continue

        nums = []
        for word in words:
            num = int("".join(str(mapping[ch]) for ch in word))
            nums.append(num)

        if sum(nums[:-1]) == nums[-1]:
            if on_done:
                on_done(
                    {
                        "mapping": mapping,
                        "nums": nums,
                        "words": words,
                        "letters": letters,
                        "leading": leading,
                    },
                    None,
                )
            return

    if on_done:
        on_done(None, "No solution found.")


def build_explanation(result):
    """
    Returns a list of (kind, text) explanation steps.
    kind: 'head' | 'sub' | 'plain' | 'good' | 'warn' | 'code' | 'sep'
    """
    mapping = result["mapping"]
    nums = result["nums"]
    words = result["words"]
    leading = result["leading"]
    steps = []

    add_words = words[:-1]
    ans_word = words[-1]
    add_nums = nums[:-1]
    ans_num = nums[-1]
    col_width = max(len(w) for w in words)

    # Step 1
    steps.append(("head", "Step 1 — What is an alphametic?"))
    steps.append(
        (
            "plain",
            "An alphametic is a math puzzle where letters stand for digits.\n"
            "Every different letter gets a different digit (0-9).\n"
            "The arithmetic equation must hold true.",
        )
    )
    steps.append(("sep", ""))

    # Step 2
    steps.append(("head", "Step 2 — The puzzle"))
    for w in add_words:
        steps.append(("code", f"   {w:>{col_width}}"))
    steps.append(("code", f" + {'_' * col_width}"))
    steps.append(("code", f"   {ans_word:>{col_width}}"))
    steps.append(("sep", ""))

    # Step 3
    steps.append(("head", "Step 3 — The rules"))
    steps.append(
        ("plain", "1. Each letter maps to a unique digit from 0 to 9."))
    steps.append(("plain", "2. No two letters share the same digit."))
    leading_str = ", ".join(sorted(leading))
    steps.append(
        (
            "warn",
            f"3. Leading letters ({leading_str}) cannot be 0.\n"
            f"   A number cannot start with the digit zero.",
        )
    )
    steps.append(("sep", ""))

    # Step 4
    steps.append(("head", "Step 4 — How does the solver find it?"))
    steps.append(
        (
            "plain",
            "It tries every possible way to assign digits to letters\n"
            "(called a permutation). For each assignment it checks\n"
            "whether the addition works out. This is called\n"
            "brute-force search or exhaustive search.",
        )
    )
    all_letters = sorted(mapping.keys())
    steps.append(
        (
            "plain",
            f"There are {len(all_letters)} unique letters: {
                ', '.join(all_letters)}\n"
            f"That means up to 10 x 9 x 8 x ... possibilities to try.",
        )
    )
    steps.append(("sep", ""))

    # Step 5
    steps.append(("head", "Step 5 — The winning assignment"))
    steps.append(("plain", "Here is the digit each letter maps to:"))
    for k in sorted(mapping):
        flag = "  <- cannot be 0 (leading letter)" if k in leading else ""
        steps.append(("code", f"   {k}  ->  {mapping[k]}{flag}"))
    steps.append(("sep", ""))

    # Step 6
    steps.append(("head", "Step 6 — Substituting letters with digits"))
    steps.append(("plain", "Replace every letter with its digit:"))
    for w, n in zip(words[:-1], nums[:-1]):
        digit_str = "".join(str(mapping[c]) for c in w)
        steps.append(
            ("code", f"   {
             w:>{col_width}}  ->  {digit_str:>{col_width}}  (= {n})")
        )
    digit_str = "".join(str(mapping[c]) for c in ans_word)
    steps.append(
        (
            "code",
            f"   {ans_word:>{
                col_width}}  ->  {digit_str:>{col_width}}  (= {ans_num})",
        )
    )
    steps.append(("sep", ""))

    # Step 7 — column addition
    steps.append(
        ("head", "Step 7 — Column-by-column addition (right to left)"))
    steps.append(
        (
            "plain",
            "Let's verify the addition one column at a time,\n"
            "just like you would do it on paper with carry:",
        )
    )

    max_len = max(len(str(n)) for n in nums)
    padded_add = [str(n).zfill(max_len) for n in add_nums]

    carry = 0
    for col in range(max_len - 1, -1, -1):
        digits = [int(s[col]) for s in padded_add]
        total_col = sum(digits) + carry
        result_d = total_col % 10
        new_carry = total_col // 10
        pos = max_len - col
        digit_sum = " + ".join(str(d) for d in digits)
        if carry:
            digit_sum += f" + {carry}(carry)"
        carry_out = f"  ->  carry {new_carry} left" if new_carry else ""
        steps.append(("sub", f"  Column {pos} (from right):"))
        steps.append(
            ("code", f"   {digit_sum} = {
             total_col}  ->  write {result_d}{carry_out}")
        )
        carry = new_carry

    steps.append(("sep", ""))

    # Step 8
    steps.append(("head", "Step 8 — Final verification"))
    lhs = " + ".join(str(n) for n in add_nums)
    steps.append(("code", f"   {lhs}  =  {ans_num}"))
    if sum(add_nums) == ans_num:
        steps.append(
            ("good", "The equation holds! This is the correct solution."))
    else:
        steps.append(
            ("warn", "Something went wrong — equation does not balance."))
    steps.append(("sep", ""))

    # Step 9
    steps.append(("head", "Step 9 — Is this the only solution?"))
    steps.append(
        (
            "plain",
            "The solver stops at the first valid assignment it finds.\n"
            "Most well-formed alphametics have exactly one solution,\n"
            "which is part of what makes them elegant puzzles.\n"
            "You could modify the solver to find ALL solutions\n"
            "by removing the early return and collecting results.",
        )
    )

    return steps


# ─────────────────────────────────────────────
#  GUI Application
# ─────────────────────────────────────────────
class AlphameticApp:
    BG = "#0D0D0F"
    PANEL = "#16161A"
    BORDER = "#2A2A35"
    ACCENT = "#7C3AED"
    ACCENT2 = "#A855F7"
    TEXT = "#E8E8F0"
    MUTED = "#6B6B80"
    SUCCESS = "#22C55E"
    ERROR = "#EF4444"
    GOLD = "#F0A500"
    CYAN = "#38BDF8"
    MONO = ("Courier New", 11)
    BTN_F = ("Segoe UI", 10, "bold")

    EXAMPLES = [
        "SEND + MORE = MONEY",
        "BASE + BALL = GAMES",
        "EAT + THAT = APPLE",
        "TO + GO = OUT",
    ]

    def __init__(self, root):
        self.root = root
        self.root.title("Alphametic Solver")
        self.root.geometry("820x740")
        self.root.resizable(True, True)
        self.root.configure(bg=self.BG)
        self._solving = False
        self._last_result = None
        self._build_ui()

    # ── Layout ──────────────────────────────
    def _build_ui(self):
        self._build_header()
        self._build_input_panel()
        self._build_control_bar()
        self._build_notebook()
        self._build_statusbar()

    def _build_header(self):
        hdr = tk.Frame(self.root, bg=self.BG)
        hdr.pack(fill="x", padx=30, pady=(20, 0))
        tk.Label(
            hdr, text="a", font=("Georgia", 30, "bold"), fg=self.ACCENT2, bg=self.BG
        ).pack(side="left")
        tk.Label(
            hdr,
            text=" Alphametic Solver",
            font=("Georgia", 24, "bold"),
            fg=self.TEXT,
            bg=self.BG,
        ).pack(side="left", pady=4)
        tk.Label(
            hdr,
            text="Each letter = a unique digit  |  Leading letters != 0",
            font=("Segoe UI", 9),
            fg=self.MUTED,
            bg=self.BG,
        ).pack(side="right", anchor="s")
        tk.Frame(self.root, height=1, bg=self.BORDER).pack(
            fill="x", padx=30, pady=(12, 0)
        )

    def _build_input_panel(self):
        panel = tk.Frame(
            self.root,
            bg=self.PANEL,
            highlightbackground=self.BORDER,
            highlightthickness=1,
        )
        panel.pack(fill="x", padx=30, pady=16)
        inner = tk.Frame(panel, bg=self.PANEL)
        inner.pack(padx=20, pady=16, fill="x")

        tk.Label(
            inner,
            text="P U Z Z L E",
            font=("Segoe UI", 8, "bold"),
            fg=self.MUTED,
            bg=self.PANEL,
        ).grid(row=0, column=0, sticky="w", pady=(0, 4))

        ef = tk.Frame(inner, bg=self.ACCENT, padx=2, pady=2)
        ef.grid(row=1, column=0, sticky="ew")
        inner.columnconfigure(0, weight=1)

        self.entry = tk.Entry(
            ef,
            font=("Courier New", 15, "bold"),
            bg="#1E1E28",
            fg=self.TEXT,
            insertbackground=self.ACCENT2,
            relief="flat",
            width=40,
        )
        self.entry.pack(ipady=10, ipadx=10, fill="x")
        self.entry.insert(0, "SEND + MORE = MONEY")
        self.entry.bind("<Return>", lambda e: self._start_solve())

        ex_frame = tk.Frame(inner, bg=self.PANEL)
        ex_frame.grid(row=2, column=0, sticky="w", pady=(10, 0))
        tk.Label(
            ex_frame,
            text="Examples:",
            font=("Segoe UI", 9),
            fg=self.MUTED,
            bg=self.PANEL,
        ).pack(side="left", padx=(0, 8))
        for ex in self.EXAMPLES:
            short = ex.split("=")[0].strip()
            tk.Button(
                ex_frame,
                text=short,
                font=("Courier New", 9),
                fg=self.ACCENT2,
                bg="#1E1E28",
                relief="flat",
                cursor="hand2",
                activeforeground=self.TEXT,
                activebackground=self.ACCENT,
                padx=8,
                pady=3,
                command=lambda p=ex: self._load_example(p),
            ).pack(side="left", padx=3)

    def _build_control_bar(self):
        bar = tk.Frame(self.root, bg=self.BG)
        bar.pack(padx=30, pady=(0, 12), fill="x")

        self.btn_solve = self._btn(
            bar, ">  SOLVE", self.ACCENT, self._start_solve)
        self.btn_solve.pack(side="left", padx=(0, 8))
        self._btn(bar, "~  CLEAR", self.BORDER, self._clear, fg=self.TEXT).pack(
            side="left", padx=(0, 8)
        )
        self._btn(bar, "x  EXIT", "#2A1A1A", self._confirm_exit, fg=self.ERROR).pack(
            side="right"
        )

        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "P.Horizontal.TProgressbar",
            troughcolor=self.PANEL,
            background=self.ACCENT,
            bordercolor=self.BORDER,
            lightcolor=self.ACCENT2,
            darkcolor=self.ACCENT,
        )
        self.progress = ttk.Progressbar(
            bar, style="P.Horizontal.TProgressbar", length=180, mode="indeterminate"
        )
        self.progress.pack(side="left", padx=(16, 0), ipady=3)
        self.prog_lbl = tk.Label(
            bar, text="", font=("Segoe UI", 9), fg=self.MUTED, bg=self.BG
        )
        self.prog_lbl.pack(side="left", padx=8)

    def _btn(self, parent, text, bg, cmd, fg="white"):
        return tk.Button(
            parent,
            text=text,
            font=self.BTN_F,
            fg=fg,
            bg=bg,
            relief="flat",
            cursor="hand2",
            activeforeground=self.TEXT,
            activebackground=self.ACCENT,
            padx=16,
            pady=8,
            command=cmd,
        )

    def _build_notebook(self):
        style = ttk.Style()
        style.configure(
            "Dark.TNotebook",
            background=self.BG,
            bordercolor=self.BORDER,
            tabmargins=[0, 0, 0, 0],
        )
        style.configure(
            "Dark.TNotebook.Tab",
            background=self.PANEL,
            foreground=self.MUTED,
            padding=[16, 8],
            font=("Segoe UI", 9, "bold"),
            bordercolor=self.BORDER,
        )
        style.map(
            "Dark.TNotebook.Tab",
            background=[("selected", self.ACCENT)],
            foreground=[("selected", "white")],
        )

        self.nb = ttk.Notebook(self.root, style="Dark.TNotebook")
        self.nb.pack(fill="both", expand=True, padx=30, pady=(0, 10))

        self.tab_out = tk.Frame(self.nb, bg=self.PANEL)
        self.nb.add(self.tab_out, text="  Output  ")
        self._build_output_tab(self.tab_out)

        self.tab_learn = tk.Frame(self.nb, bg=self.PANEL)
        self.nb.add(self.tab_learn, text="  How It's Solved  ")
        self._build_learn_tab(self.tab_learn)

    # ── Output tab ───────────────────────────
    def _build_output_tab(self, parent):
        top = tk.Frame(parent, bg=self.PANEL)
        top.pack(fill="x", padx=14, pady=(10, 0))
        tk.Label(
            top,
            text="RESULT",
            font=("Segoe UI", 8, "bold"),
            fg=self.MUTED,
            bg=self.PANEL,
        ).pack(side="left")
        tk.Button(
            top,
            text="Copy",
            font=("Segoe UI", 8),
            fg=self.MUTED,
            bg=self.PANEL,
            relief="flat",
            cursor="hand2",
            activeforeground=self.TEXT,
            activebackground=self.BORDER,
            command=self._copy_output,
        ).pack(side="right")

        self.output = tk.Text(
            parent,
            font=self.MONO,
            bg=self.PANEL,
            fg=self.TEXT,
            relief="flat",
            state="disabled",
            wrap="word",
            selectbackground=self.ACCENT,
            insertbackground=self.ACCENT2,
            pady=8,
            padx=14,
            spacing2=3,
        )
        sb = ttk.Scrollbar(parent, command=self.output.yview)
        self.output.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y", pady=6)
        self.output.pack(fill="both", expand=True, padx=(2, 0), pady=(4, 8))

        self.output.tag_configure(
            "header", foreground=self.ACCENT2, font=("Courier New", 12, "bold")
        )
        self.output.tag_configure(
            "success", foreground=self.SUCCESS, font=("Courier New", 11, "bold")
        )
        self.output.tag_configure(
            "error", foreground=self.ERROR, font=("Courier New", 11)
        )
        self.output.tag_configure("muted", foreground=self.MUTED)
        self.output.tag_configure(
            "mapping", foreground=self.GOLD, font=("Courier New", 11)
        )
        self.output.tag_configure(
            "verify", foreground=self.CYAN, font=("Courier New", 13, "bold")
        )
        self.output.tag_configure("divider", foreground=self.BORDER)

        self._print_welcome()

    # ── Learn tab ────────────────────────────
    def _build_learn_tab(self, parent):
        top = tk.Frame(parent, bg=self.PANEL)
        top.pack(fill="x", padx=14, pady=(10, 0))
        tk.Label(
            top,
            text="STEP-BY-STEP EXPLANATION",
            font=("Segoe UI", 8, "bold"),
            fg=self.MUTED,
            bg=self.PANEL,
        ).pack(side="left")
        tk.Button(
            top,
            text="Copy",
            font=("Segoe UI", 8),
            fg=self.MUTED,
            bg=self.PANEL,
            relief="flat",
            cursor="hand2",
            activeforeground=self.TEXT,
            activebackground=self.BORDER,
            command=self._copy_learn,
        ).pack(side="right")

        self.learn = tk.Text(
            parent,
            font=("Segoe UI", 10),
            bg=self.PANEL,
            fg=self.TEXT,
            relief="flat",
            state="disabled",
            wrap="word",
            selectbackground=self.ACCENT,
            pady=8,
            padx=14,
            spacing1=1,
            spacing2=4,
        )
        sb2 = ttk.Scrollbar(parent, command=self.learn.yview)
        self.learn.configure(yscrollcommand=sb2.set)
        sb2.pack(side="right", fill="y", pady=6)
        self.learn.pack(fill="both", expand=True, padx=(2, 0), pady=(4, 8))

        self.learn.tag_configure(
            "head", foreground=self.ACCENT2, font=("Segoe UI", 11, "bold")
        )
        self.learn.tag_configure(
            "sub", foreground=self.GOLD, font=("Segoe UI", 10, "bold")
        )
        self.learn.tag_configure(
            "plain", foreground=self.TEXT, font=("Segoe UI", 10))
        self.learn.tag_configure(
            "code", foreground=self.CYAN, font=("Courier New", 11))
        self.learn.tag_configure(
            "good", foreground=self.SUCCESS, font=("Segoe UI", 11, "bold")
        )
        self.learn.tag_configure(
            "warn", foreground="#FFA500", font=("Segoe UI", 10))
        self.learn.tag_configure(
            "sep", foreground=self.BORDER, font=("Courier New", 8))
        self.learn.tag_configure(
            "muted", foreground=self.MUTED, font=("Segoe UI", 10))

        self._learn_placeholder()

    def _learn_placeholder(self):
        self._lwrite("\n  How It's Solved\n", "head")
        self._lwrite("  " + "-" * 50 + "\n", "sep")
        self._lwrite(
            "\n  Solve a puzzle first, then come back here\n", "muted")
        self._lwrite("  for a full step-by-step walkthrough.\n\n", "muted")
        self._lwrite("  The guide covers:\n", "muted")
        self._lwrite("    - What alphametics are\n", "muted")
        self._lwrite("    - The constraints (rules)\n", "muted")
        self._lwrite("    - How brute-force search works\n", "muted")
        self._lwrite("    - Letter to digit substitution\n", "muted")
        self._lwrite("    - Column-by-column addition with carries\n", "muted")
        self._lwrite("    - Final verification\n", "muted")

    # ── Text helpers ─────────────────────────
    def _write(self, text, tag=None):
        self.output.config(state="normal")
        if tag:
            self.output.insert("end", text, tag)
        else:
            self.output.insert("end", text)
        self.output.see("end")
        self.output.config(state="disabled")

    def _lwrite(self, text, tag=None):
        self.learn.config(state="normal")
        if tag:
            self.learn.insert("end", text, tag)
        else:
            self.learn.insert("end", text)
        self.learn.see("end")
        self.learn.config(state="disabled")

    def _clear_output(self):
        self.output.config(state="normal")
        self.output.delete("1.0", "end")
        self.output.config(state="disabled")

    def _clear_learn(self):
        self.learn.config(state="normal")
        self.learn.delete("1.0", "end")
        self.learn.config(state="disabled")

    def _print_welcome(self):
        self._write("  Alphametic Solver\n", "header")
        self._write("  " + "-" * 38 + "\n", "divider")
        self._write("  Each letter maps to a unique digit (0-9).\n", "muted")
        self._write("  Leading letters cannot be zero.\n\n", "muted")
        self._write("  Format:   WORD + WORD = WORD\n", "muted")
        self._write("  Classic:  SEND + MORE = MONEY\n\n", "muted")
        self._write("  Press SOLVE or hit Enter to begin.\n", "muted")

    # ── Actions ──────────────────────────────
    def _load_example(self, puzzle):
        self.entry.delete(0, "end")
        self.entry.insert(0, puzzle)
        self._set_status(f"Loaded: {puzzle}")

    def _clear(self):
        self.entry.delete(0, "end")
        self._clear_output()
        self._clear_learn()
        self._print_welcome()
        self._learn_placeholder()
        self._set_status("Cleared  |  Enter a new puzzle")
        self.progress.stop()
        self.prog_lbl.config(text="")
        self._solving = False
        self._last_result = None
        self.btn_solve.config(text=">  SOLVE", state="normal")

    def _confirm_exit(self):
        if messagebox.askyesno(
            "Exit", "Exit Alphametic Solver?", icon="question", parent=self.root
        ):
            self.root.destroy()

    def _copy_output(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(self.output.get("1.0", "end").strip())
        self._set_status("Output copied")

    def _copy_learn(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(self.learn.get("1.0", "end").strip())
        self._set_status("Explanation copied")

    def _set_status(self, msg):
        self.status.config(text=msg)

    # ── Solver ───────────────────────────────
    def _start_solve(self):
        if self._solving:
            return
        puzzle = self.entry.get().strip()
        if not puzzle:
            messagebox.showwarning(
                "Empty", "Please enter a puzzle first.", parent=self.root
            )
            return

        self._solving = True
        self._clear_output()
        self._clear_learn()
        self.btn_solve.config(text="Solving...", state="disabled")
        self.progress.start(12)
        self._set_status(f"Solving: {puzzle.upper()}")

        self._write(f"  Puzzle : {puzzle.upper()}\n", "header")
        self._write("  " + "-" * 38 + "\n", "divider")
        self._write("  Searching...\n\n", "muted")

        threading.Thread(
            target=solve_puzzle,
            args=(puzzle,),
            kwargs={"on_progress": self._on_progress,
                    "on_done": self._on_done},
            daemon=True,
        ).start()

    def _on_progress(self, checked, total):
        pct = int(checked / total * 100) if total else 0
        self.root.after(
            0, lambda: self.prog_lbl.config(
                text=f"{pct}%  ({checked:,} tried)")
        )

    def _on_done(self, result, error):
        def update():
            self.progress.stop()
            self._solving = False
            self.btn_solve.config(text=">  SOLVE", state="normal")

            if error:
                self._write(f"  X  {error}\n", "error")
                self._set_status(f"No solution: {error}")
                self.prog_lbl.config(text="")
                return

            self._last_result = result
            mapping = result["mapping"]
            nums = result["nums"]
            words = result["words"]

            # Output tab
            self._write("  Solution Found!\n\n", "success")
            self._write("  Letter -> Digit\n", "muted")
            self._write("  " + "-" * 38 + "\n", "divider")
            for k in sorted(mapping):
                self._write(f"    {k}  ->  {mapping[k]}\n", "mapping")
            self._write("\n  Verification\n", "muted")
            self._write("  " + "-" * 38 + "\n", "divider")
            eq = (
                "  "
                + " + ".join(str(n) for n in nums[:-1])
                + "  =  "
                + str(nums[-1])
                + "\n"
            )
            self._write(eq, "verify")

            # Learn tab
            self._populate_learn(result)

            self._set_status(
                "Solution found!  |  See 'How It's Solved' tab for a full walkthrough"
            )
            self.prog_lbl.config(text="Done")
            self.nb.select(self.tab_learn)

        self.root.after(0, update)

    def _populate_learn(self, result):
        steps = build_explanation(result)
        SEP_LINE = "  " + "-" * 52 + "\n"

        for kind, text in steps:
            if kind == "sep":
                self._lwrite(SEP_LINE, "sep")
                self._lwrite("\n", "plain")
            elif kind == "head":
                self._lwrite(f"\n  {text}\n", "head")
            elif kind == "sub":
                self._lwrite(f"{text}\n", "sub")
            elif kind == "code":
                self._lwrite(f"{text}\n", "code")
            elif kind == "good":
                self._lwrite(f"\n  {text}\n", "good")
            elif kind == "warn":
                self._lwrite(f"  {text}\n", "warn")
            else:
                for line in text.split("\n"):
                    self._lwrite(f"  {line}\n", "plain")

    # ── Status bar ───────────────────────────
    def _build_statusbar(self):
        tk.Frame(self.root, height=1, bg=self.BORDER).pack(fill="x", padx=30)
        self.status = tk.Label(
            self.root,
            text="Ready  |  Enter a puzzle and press SOLVE",
            font=("Segoe UI", 9),
            fg=self.MUTED,
            bg=self.BG,
            anchor="w",
        )
        self.status.pack(fill="x", padx=30, pady=(5, 8))


# ─────────────────────────────────────────────
#  Entry Point
# ─────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app = AlphameticApp(root)
    root.mainloop()
