# Evaluate the merged application

**Chapter 12.6 field experiment.** [From delegation to a working board](../DISPATCH.md)
includes the failed routing proposal, the review decisions and three measured runs.
Use the reader ZIP, main or tag `book-v2-ch14.6` for this addition.
The original `book-v2-ch14.4` exercises are unchanged.

From start run `python lab.py check-start` and `python lab.py init-repo --completed`.
Merge cli and board in the printed main directory. Implement evaluate.py and
run `python lab.py assess` before and after fixing the board routing argument.
Run `python lab.py compare` for local branch timings, then `python lab.py test all`.
The end directory also supports `python lab.py demo` without configuration.

## Book listings

Paths start at the repository root.

| Source file | Listing | Region |
|---|---|---|
| `ch12/end/evaluate.py` | 12.1 | `check` |
| `ch12/crosscheck.py` | 12.2 | `cases` |
| `ch12/end/evaluate.py` | 12.3 | `decision` |
