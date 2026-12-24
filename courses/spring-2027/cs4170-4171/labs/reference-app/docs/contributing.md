# Contributing

You need Python 3.7 or newer.

1. Create a branch from `integration`.
2. Make your change with tests. Each service has its own test module in `tests/`.
3. Run the whole suite with `python3 run_tests.py` and make sure it passes.
4. Start the shop with `python3 -m shop serve` and check the page at http://127.0.0.1:8000/.
5. Open a pull request against `integration`. Name the requirements your change affects (R-numbers from [requirements.md](requirements.md)).

Keep changes small. Don't change the payment interface; talk to the payments team first.
