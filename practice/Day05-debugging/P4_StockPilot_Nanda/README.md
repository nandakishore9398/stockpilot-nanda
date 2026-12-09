# 🐞 Day 5 – Debugging Drill: StockPilot

**Owner:** Ambure Nanda Kishore
**Time box:** 3 hours
**Files:** `inventory.py` (buggy code) • `test_inventory.py` (tests) • `bug_report.md` (fill this in)

## 📖 The story
Your teammate wrote the StockPilot inventory module in a hurry before going on leave. The shop owner is upset: the keyboard at its reorder level never shows as low stock, a failed order still reduced the stock, and the GST value looks tiny.

There are **exactly 9 bugs** in `inventory.py`. Your job is to find and fix ALL of them, like a detective. 🕵️

## 🚫 Rules
1. **No AI tools** and no searching for the answer. Use only the Python docs and the VS Code debugger.
2. **Do not use `print()` to find bugs.** Use **breakpoints** and step through the code (Step Over F10, Step Into F11), and watch
   the values in the **Variables** and **Watch** panels.
3. **Do not change `test_inventory.py`.** The tests describe the correct behaviour.
4. **Change as little code as possible.** Fix the bug; don't rewrite whole functions.
5. Above every fix, add a comment in your own words:
   `# FIX 3: the loop added... instead of..., so the total was...`
6. Fill in one row of `bug_report.md` for every bug.

## 🧸 Steps
1. Open this folder in VS Code. Create a venv and install pytest:
   ```
   python -m venv .venv
   .venv\Scripts\activate
   pip install pytest
   ```
2. Run the demo and compare its output with the **expected output** below:
   `python inventory.py`
3. Run the tests: `python -m pytest -v`. Many tests will fail. That's expected!
4. Pick **one** failing test. Read its name and code: what *should* happen?
5. Put a breakpoint inside the function that test calls. In the **Testing** panel (flask icon), right-click the test and choose **Debug Test**,
   or press F5 on `inventory.py`.
6. Step line by line. Find the exact line where the value becomes wrong. That's the bug.
7. Fix it, add your `# FIX n:` comment, run the tests again, then fill in `bug_report.md`.
8. Repeat until **all tests pass** and the demo output matches the expected output.
9. Commit on a branch `fix/debugging-drill` and raise a Pull Request.

## ✅ Expected demo output (after ALL bugs are fixed)
```
Low stock: ['KEY-2002']
Stock value of mice incl. GST: Rs 23600.0
Order total after discount: Rs 54900.0
Last movement: ('MOU-1001', -2, 'order')
SKU 'ABC-X234' valid? False
```

## 💡 Hints
- Read every docstring carefully. Several bugs break a promise written in the docstring.
- Look closely at `<` vs `<=`, `=` vs `+=`, `and` vs `or`, and the order of `if` / `elif`.
- One fix can make a different test fail for a new reason. Keep going!

## 🏁 You're done when
- [ ] `python -m pytest -v` shows **all tests passed**
- [ ] The demo output matches the expected output exactly
- [ ] Every fix has a `# FIX n:` comment
- [ ] `bug_report.md` has 9 rows
- [ ] A PR is raised and today's timesheet row is filled in
