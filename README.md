# Automated IT Security Log Auditor

A lightweight Python automation tool that reads daily staff login alerts from `security_logs.csv`, validates failed login counts against rules in `settings.json`, flags corrupted or invalid rows without crashing, and generates clean summary reports inside `output/`.

## Project Structure
- `security_logs.csv` — Daily input log file (read-only; never modified)
- `settings.json` — Risk threshold limits (`medium_limit`, `high_limit`) with no hardcoded secrets
- `audit_script.py` — Main Python automation script
- `test_audit_script.py` — Automated `pytest` unit tests
- `output/` — Generated reports (`summary.txt`, `flagged_records.csv`, `audit.log`)

## Setup
1. Ensure **Python 3.10+** is installed (`python --version`).
2. Install `pytest` to run automated tests:
   ```bash
   pip install pytest
   ```
3. Confirm `audit_script.py`, `security_logs.csv`, and `settings.json` are in the same folder.

## Operation (How to Run)
Run the script from the project folder:
```bash
python audit_script.py
```
To test safe error handling with an intentionally missing file:
```bash
python audit_script.py missing_file.csv
```
Check the `output/` folder for:
- `output/summary.txt` — Total valid active alerts and total failed login attempts.
- `output/flagged_records.csv` — Rows rejected for missing, text, or non-positive values (flagged for human review; never counted as 0).
- `output/audit.log` — Timestamped log of all processed and skipped rows.

## Running Automated Tests
```bash
pytest -v
```

## Troubleshooting
| Error / Issue | Cause | Fix |
| :--- | :--- | :--- |
| `FileNotFoundError` | `security_logs.csv` or `settings.json` is missing or misspelled | Check the spelling and confirm the file is in the same folder as `audit_script.py`. |
| `KeyError` | A CSV column heading or JSON key was renamed | Verify CSV headers are `reference,username,attempts,status` and JSON keys match `settings.json`. |
| Row appears in `flagged_records.csv` | Value in `attempts` is blank (`""`), text (`"abc"`), or `<= 0` | Review the original row manually; the script safely excludes it so totals stay accurate. |