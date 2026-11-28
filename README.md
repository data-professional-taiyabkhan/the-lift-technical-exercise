# The Lift: Engineering Technical Exercise

Submission by Mohammad Taiyab Khan.

## What's in here

| Folder | Contents |
|---|---|
| `TaskA/` | Part A answers (closed book, written without AI or search) |
| `TaskB1/` | Task 1: `summary.py` (`summarise_week`) and `test_summary.py` (pytest) |
| `TaskB2/` | Task 2: the list of problems (`.md`) and the rewritten route (`.py`) |
| `TaskC/` | Task 3: how I worked, and where I did and didn't use AI |

## Setup and running the tests

Needs Python 3.11 or later.

```
pip install -r requirements.txt
python -m pytest -v
```

Run this from the top-level folder (the one containing this README). The tests import `TaskB1.summary`, so running from inside `TaskB1/` will fail.

The Task 2 rewrite is for reading, not running. It depends on authentication helpers (`get_current_user`, `get_user_scoped_supabase`, `user_can_access_child`) that I can't see, so it isn't covered by the tests. If it were run, it would also need `fastapi` and `supabase`.

## Assumptions for Task 1

- **Window:** "the seven days up to and including `reference_date`" means 00:00 on `reference_date` minus 6 days through 23:59:59 on `reference_date`, in UTC.
- **Timezones:** timestamps without a timezone are treated as UTC. Timestamps with one (including a trailing `Z`) are converted to UTC.
- **Date-only timestamps** (with no time part) are rejected.
- **Out-of-window check-ins** are listed in the rejected records with the reason "outside the 7-day window". The spec doesn't say whether they should be rejected or silently ignored; Task 3 explains this choice.
- **Splitting into halves:** with an odd number of check-ins, the middle one goes into the later half.
- **Trend:** "more than 0.5" is strict, so a difference of exactly 0.5 is `"steady"`.
- **Rounding:** the mean uses Python's `round(x, 1)`, which rounds exact halves to the nearest even digit.
- **Output shape:** each child maps to `{"count", "mean", "trend", "insufficient_data"}`. When `insufficient_data` is `True`, `trend` is `None`.
