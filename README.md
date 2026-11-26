# Equipment Loan Booking

Reserve shared equipment without double-booking it. This Python CLI simulates loans and stores them in SQLite. The equipment and dates below are synthetic.

## Setup and example

Use Python 3.10 or later. Run from the repository root. No dependencies are needed.

```text
$ python3 booking.py Projector 2026-12-01 2026-12-03
Booked loan #1.
$ python3 booking.py projector 2026-12-02 2026-12-04
Booking failed: Overlaps loan #1.
$ python3 booking.py Projector 2026-12-03 2026-12-04
Booked loan #2.
```

Start with a fresh database to reproduce the IDs. The default database is `loans.db`. Pass `--db demo.db` to use a different file.

## Skills demonstrated

- Python CLI design and date validation
- Parameterized SQLite queries and transactions

Dates are half-open. The return day is available for another loan. The app acquires a SQLite write lock before checking for conflicts, so two writes through the CLI cannot both pass the check for the same interval.

## Tests

Run `python3 -m unittest -v`. The smoke test checks that a loan persists. The edge-case test checks that an overlap is rejected and a back-to-back loan succeeds.

## Limitations

The simulator uses calendar days and identifies equipment by name. It has no inventory catalog, cancellations, or user accounts. Direct writes to the database can bypass the overlap check.

## Resume bullet

- Built a Python and SQLite CLI for reserving shared equipment, using write transactions to enforce reservation rules and integration tests to verify persistence, overlap rejection, and consecutive loans.
