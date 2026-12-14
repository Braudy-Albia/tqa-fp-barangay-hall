# Barangay Certificate Request System

IT-TESTQUA31 Final Project. A system for the Barangay Hall of Barangay Babag, Lapu-Lapu City, to handle certificate and clearance requests, with full QA testing. Fake data only.

## Team

|Full name|GitHub username|Role|
|-|-|-|
|Christian Braudy G. Albia|Braudy-Albia|Test Lead, Developer, Automation Tester|
|Joseph Vincent Dabatos|Jv Dabatos|Test Lead, Developer, Manual and Non-Functional Tester, Automation Tester|

## How to run the app

1. Install Python 3.14 and Git, then clone this repository.
2. `cd app`
3. `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and set your own demo passwords and secret key. `.env` is never committed.
5. `python seed.py` (creates `barangay.db` with 3 accounts and 12 fake requests)
6. `python app.py`, then open http://localhost:5000

Demo accounts: `resident1`, `resident2` (Resident) and `secretary` (Barangay Secretary), with the passwords from your `.env`.

## How to run the tests

Run these from the repository root while the app is running. Run `python seed.py` again before each full test run.

| Tests | Command |
|---|---|
| Unit (11 tests) | `python -m unittest discover -s tests/unit -v` |
| Robot Framework (11 UI tests) | `pip install robotframework robotframework-seleniumlibrary`, copy `tests/robot/secrets.robot.example` to `tests/robot/secrets.robot` and set the passwords, then `robot -d evidence/robot tests/robot` |
| Robot smoke tests only | `robot -d evidence/robot --include smoke tests/robot` |
| Postman (9 requests) | Import `tests/postman/*.json` into Postman, set `residentPassword` in the environment, then run the collection |
| Lighthouse | Chrome DevTools, Lighthouse tab, Performance and Accessibility |

## Repository structure

| Folder | Contents |
|---|---|
| `app/` | Flask system: `app.py` (pages and JSON API), `logic.py` (fees, references, validation), `db.py`, `seed.py`, templates |
| `docs/` | Milestone PDFs, use case diagram and mockups |
| `tests/unit/` | Python unittest tests |
| `tests/robot/` | Robot Framework suite and keywords |
| `tests/postman/` | Postman collection and environment |
| `evidence/` | Screenshots and reports by milestone |
