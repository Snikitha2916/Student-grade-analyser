# 📊 Student Academic Performance Analyzer

An interactive dashboard that turns raw student marks into rankings, grades, charts and machine learning insights. Built with Python and Streamlit as part of my **AI & ML Internship at Codomax Digital Solutions**.

![Dashboard overview](screenshots/dashboard.png)

---

## ✨ Features

- **Automated grading:** calculates total marks, percentage, grade and pass/fail status for every student
- **Merit leaderboard:** ranked table with progress bars and color-coded results
- **Individual scorecards:** per-student summary with a subject-wise radar chart compared to the class average
- **Visual analysis:** grade distribution and class average by subject, built with Plotly
- **K-Means clustering:** groups students into *Needs Support*, *Average* and *High Performers*
- **Score prediction:** a linear regression model predicts a subject score from the other subjects
- **At-risk detection:** flags students who failed a subject, scored below 50%, or have very uneven marks
- **Auto-generated insights:** strongest and weakest subjects for the class
- **CSV export:** download the full performance report in one click
- **Sample data:** load 15 sample students instantly to explore the dashboard
- **Switchable dark themes:** pick a color theme from the sidebar

---

## 🛠️ Tech Stack

| Area | Tools |
|---|---|
| Language | Python 3 |
| Web app | Streamlit |
| Data processing | Pandas |
| Visualization | Plotly |
| Machine learning | scikit-learn (K-Means, PCA, Linear Regression) |
| Editor | VS Code |

---

## 📁 Project Structure

```
student-grade-analyser/
├── app.py               # Streamlit dashboard (UI, charts, ML insights)
├── grade_analyzer.py    # Core logic: grading, pass/fail, ranking
├── requirements.txt     # Python dependencies
├── .streamlit/
│   └── config.toml      # Theme colors
└── screenshots/         # Images used in this README
```

---

## 🚀 Getting Started

**1. Clone the repository**

```bash
git clone https://github.com/<your-username>/<your-repo-name>.git
cd <your-repo-name>
```

**2. Install dependencies**

```bash
pip install -r requirements.txt
```

**3. Run the app**

```bash
python -m streamlit run app.py
```

The dashboard opens in your browser at `http://localhost:8501` (Streamlit may use another port, such as 8502, if 8501 is busy).

---

## 📖 How to Use

1. Enter a student's name, roll number and marks in the sidebar, then click **Analyze & Add**.
2. Or click **Load sample data** to add 15 sample students.
3. Explore the four tabs:
   - **Overview:** leaderboard, grade distribution and class averages
   - **Scorecard:** pick a student to see their details and radar chart
   - **AI Insights:** at-risk students, K-Means groups and the score predictor
   - **Data:** full records table and CSV download
4. Use the **Color theme** dropdown in the sidebar to change the look.

---

## 🤖 Machine Learning Details

| Feature | Method | Notes |
|---|---|---|
| Student groups | K-Means on subject marks, plotted using PCA | Needs at least 4 students |
| Score predictor | Linear Regression trained on the class data | Needs at least 5 students; the model's R² score is shown |
| At-risk flags | Rule-based checks | Failed subject, below 50% overall, or a 40+ mark gap between subjects |

> The predictor is a simple demonstration model. Its accuracy improves as more student records are added.

---

## ⚙️ Customization

- **Grades and pass mark:** edit the grading rules and `PASS_MARK` in `grade_analyzer.py`
- **Subjects:** change the `SUBJECTS` list in `grade_analyzer.py`
- **Theme:** set `ACTIVE_THEME` near the top of `app.py`, and update the matching colors in `.streamlit/config.toml`

---

## 🔮 Future Improvements

- Bulk upload of student marks through a CSV file
- PDF report for each student
- Tracking a student's progress across multiple exams
- Saving records to a database

---

## 📸 Screenshots

| Overview | Scorecard |
|---|---|
| ![Overview](screenshots/overview.png) | ![Scorecard](screenshots/scorecard.png) |

| AI Insights | Data |
|---|---|
| ![AI Insights](screenshots/ai-insights.png) | ![Data](screenshots/data.png) |

---

## 👩‍💻 Author

**Snikitha Sekar**
AI & ML Intern, Codomax Digital Solutions

- GitHub: [@Snikitha2916](https://github.com/Snikitha2916)
- LinkedIn: [add your profile link]

---

## 📄 Note

This project uses sample data only. No real student information is included.
