import csv
from datetime import datetime

SUBJECTS = ["Mathematics", "Computer Science", "Physics", "English", "Chemistry"]
PASS_MARK = 35.0


def get_valid_mark(subject: str) -> float:
    """Prompt until a valid numeric score between 0 and 100 is entered."""
    while True:
        raw_value = input(f"    • {subject:<18}: ").strip()
        try:
            mark = float(raw_value)
            if 0 <= mark <= 100:
                return round(mark, 2)
            print("      [Error] Score must be between 0 and 100.")
        except ValueError:
            print("      [Error] Invalid input. Please enter a numeric value.")


def determine_grade(percentage: float, is_passed: bool) -> str:
    """Map percentage and pass status to a standard academic grade."""
    if not is_passed:
        return "F"
    if percentage >= 90:
        return "O (Outstanding)"
    if percentage >= 80:
        return "A+"
    if percentage >= 70:
        return "A"
    if percentage >= 60:
        return "B+"
    if percentage >= 50:
        return "B"
    return "C"


def analyze_student(name: str, roll_no: str, marks: dict) -> dict:
    """Compute academic metrics, grade, and pass/fail status."""
    scores = list(marks.values())
    total = round(sum(scores), 2)
    max_total = len(scores) * 100
    percentage = round((total / max_total) * 100, 2) if max_total else 0.0

    failed_subjects = [subj for subj, score in marks.items() if score < PASS_MARK]
    is_passed = len(failed_subjects) == 0 and percentage >= 40.0
    status = "PASS" if is_passed else "FAIL"
    grade = determine_grade(percentage, is_passed)

    return {
        "name": name,
        "roll_no": roll_no,
        "marks": marks,
        "total": total,
        "max_total": max_total,
        "percentage": percentage,
        "grade": grade,
        "status": status,
        "failed_subjects": failed_subjects,
    }


def rank_students(records: list) -> list:
    """Return student records sorted from highest to lowest percentage."""
    return sorted(records, key=lambda r: r["percentage"], reverse=True)


def export_to_csv(records: list, filename: str = "student_performance_report.csv") -> str:
    """Export analyzed student records to a structured CSV file."""
    headers = ["Roll No", "Name", *SUBJECTS, "Total", "Percentage", "Grade", "Status"]
    with open(filename, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(headers)
        for r in records:
            writer.writerow([
                r["roll_no"],
                r["name"],
                *[r["marks"][subj] for subj in SUBJECTS],
                r["total"],
                r["percentage"],
                r["grade"],
                r["status"],
            ])
    return f"{filename} ({datetime.now().strftime('%Y-%m-%d %H:%M')})"