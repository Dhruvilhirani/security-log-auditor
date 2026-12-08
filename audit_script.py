import csv
import json
import logging
import sys
from pathlib import Path


# 1. Create output/ folder and set up the log diary
Path("output").mkdir(exist_ok=True)

logging.basicConfig(
    filename="output/audit.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)


# 2. 3-Step Validation Pipeline (Week 3 Class 1)
def validate_attempts(amount_text):
    # Check 1: Blank value
    if amount_text == "":
        return False, "Missing attempts"

    # Check 2: Whole number conversion (catches ValueError safely)
    try:
        number = int(amount_text)
    except ValueError:
        return False, "Invalid attempts"

    # Check 3: Business rule (starts with < 0 so we can demonstrate fixing the 0 bug!)
    if number <= 0:
        return False, "Attempts must be positive"

    return True, number


# 3. Classify Risk & Calculate Total (Week 2 Class 2)
def classify(attempts, settings):
    if attempts < settings["medium_limit"]:
        return "LOW"
    elif attempts < settings["high_limit"]:
        return "MEDIUM"
    else:
        return "HIGH"


def calculate_total(numbers):
    total = 0
    for number in numbers:
        total = total + number
    return total


# 4. Main Automation Workflow (Input -> Process -> Output)
def run_audit(csv_file="security_logs.csv", settings_file="settings.json"):
    try:
        with open(settings_file) as file:
            settings = json.load(file)
    except FileNotFoundError:
        print(f"Error: Settings file '{settings_file}' not found.")
        logging.error(f"Settings file not found: {settings_file}")
        return None

    valid_numbers = []
    flagged_rows = []

    try:
        with open(csv_file, newline="") as file:
            rows = csv.DictReader(file)

            for row in rows:
                ref = row["reference"]
                user = row["username"]
                raw_attempts = row["attempts"].strip()
                status = row["status"].strip()

                # Filter: only process ACTIVE alerts
                if status != "ACTIVE":
                    logging.info(f"Skipped {ref}: status is {status}")
                    continue

                is_valid, result = validate_attempts(raw_attempts)

                if not is_valid:
                    print(f"{ref} ({user}): Rejected - {result}")
                    logging.warning(f"Rejected {ref} ({user}): {result}")
                    flagged_rows.append(
                        {"reference": ref, "username": user, "reason": result}
                    )
                else:
                    risk = classify(result, settings)
                    print(f"{ref} ({user}): Valid attempts: {result} -> {risk}")
                    logging.info(f"Accepted {ref} ({user}): {result} attempts ({risk})")
                    valid_numbers.append(result)

    except FileNotFoundError:
        print(f"Error: Input file '{csv_file}' not found.")
        logging.error(f"Input file not found: {csv_file}")
        return None

    total_attempts = calculate_total(valid_numbers)

    # Save summary inside output/ (original CSV stays unchanged!)
    with open("output/summary.txt", "w") as file:
        file.write(f"Department: {settings['department']}\n")
        file.write(f"Valid Active Alerts: {len(valid_numbers)}\n")
        file.write(f"Total Failed Attempts: {total_attempts}\n")
        file.write(f"Flagged for Review: {len(flagged_rows)}\n")

    # Save bad rows separately (Missing != 0)
    with open("output/flagged_records.csv", "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=["reference", "username", "reason"])
        writer.writeheader()
        for bad_row in flagged_rows:
            writer.writerow(bad_row)

    print(f"\nDone! Total Failed Attempts: {total_attempts}")
    print("Results saved in output/summary.txt and output/flagged_records.csv")
    return total_attempts, len(valid_numbers), len(flagged_rows)


if __name__ == "__main__":
    input_file = sys.argv[1] if len(sys.argv) > 1 else "security_logs.csv"
    run_audit(csv_file=input_file)