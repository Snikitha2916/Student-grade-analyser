
# Student Grade Analyzer

def calculate_grade(average):
    if average >= 90:
        return "A+"
    elif average >= 80:
        return "A"
    elif average >= 70:
        return "B"
    elif average >= 60:
        return "C"
    elif average >= 50:
        return "D"
    else:
        return "F"


# Student details
name = input("Enter student name: ")

subjects = ["Python", "Java", "DBMS", "Maths", "English"]

marks = {}

# Get marks from user
for subject in subjects:
    mark = float(input("Enter marks in " + subject + ": "))
    marks[subject] = mark

# Calculate total and average
total = sum(marks.values())
average = total / len(subjects)

# Check pass or fail
if all(mark >= 35 for mark in marks.values()):
    result = "PASS"
else:
    result = "FAIL"

# Calculate grade
grade = calculate_grade(average)

# Display report
print("\n===== STUDENT PERFORMANCE REPORT =====")
print("Student Name:", name)

for subject, mark in marks.items():
    print(subject, ":", mark)

print("Total Marks:", total)
print("Average Marks:", round(average, 2))
print("Grade:", grade)
print("Result:", result)

print("======================================")
