import html
import inspect
import random

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from grade_analyzer import PASS_MARK, SUBJECTS, analyze_student, rank_students

try:
    from sklearn.cluster import KMeans
    from sklearn.decomposition import PCA
    from sklearn.linear_model import LinearRegression

    SKLEARN_OK = True
except ImportError:
    SKLEARN_OK = False

# ---------------------------------------------------------------------------
# Color theme: change ACTIVE_THEME to "midnight", "forest", "wine", "violet", "dark",
# "teal", "sunset", "ocean" or "rose"
# (also set primaryColor in .streamlit/config.toml to the "primary" value)
# ---------------------------------------------------------------------------
THEMES = {
    "teal": dict(g1="#0F766E", g2="#0891B2", t1="#5EEAD4", t2="#67E8F9", accent="#2DD4BF",
                 bg="#071A1A", panel="#0F2A2A", scale="Teal", primary="#14B8A6",
                 chart=["#14B8A6", "#0EA5E9", "#F59E0B", "#F472B6", "#A3E635", "#EF4444", "#8B5CF6"]),
    "sunset": dict(g1="#C2410C", g2="#DB2777", t1="#FDBA74", t2="#F9A8D4", accent="#FB923C",
                   bg="#1A0F0A", panel="#2A1810", scale="Oranges", primary="#F97316",
                   chart=["#F97316", "#EC4899", "#FACC15", "#38BDF8", "#A3E635", "#EF4444", "#A78BFA"]),
    "ocean": dict(g1="#1D4ED8", g2="#0EA5E9", t1="#93C5FD", t2="#67E8F9", accent="#60A5FA",
                  bg="#0A1226", panel="#111C3A", scale="Blues", primary="#3B82F6",
                  chart=["#3B82F6", "#06B6D4", "#F59E0B", "#F472B6", "#A3E635", "#EF4444", "#8B5CF6"]),
    "rose": dict(g1="#BE123C", g2="#9333EA", t1="#FDA4AF", t2="#D8B4FE", accent="#FB7185",
                 bg="#1A0A12", panel="#2A1220", scale="Magenta", primary="#F43F5E",
                 chart=["#F43F5E", "#A855F7", "#F59E0B", "#38BDF8", "#A3E635", "#14B8A6", "#EC4899"]),
    "dark": dict(g1="#23232F", g2="#13131B", t1="#FFFFFF", t2="#9CA3AF", accent="#E5E7EB",
                 bg="#0A0A0F", panel="#14141C", scale="Greys", primary="#D1D5DB",
                 bd="rgba(255,255,255,0.14)",
                 chart=["#E5E7EB", "#9CA3AF", "#6B7280", "#38BDF8", "#FBBF24", "#F87171", "#34D399"]),
    "midnight": dict(g1="#1E2A4A", g2="#0F172A", t1="#BFDBFE", t2="#60A5FA", accent="#60A5FA",
                     bg="#050A18", panel="#0B1430", scale="Blues", primary="#4F7CD8",
                     bd="rgba(96,165,250,0.28)",
                     chart=["#4F7CD8", "#38BDF8", "#818CF8", "#94A3B8", "#FBBF24", "#F87171", "#34D399"]),
    "forest": dict(g1="#14402F", g2="#0A1F18", t1="#BBF7D0", t2="#4ADE80", accent="#34D399",
                   bg="#050F0B", panel="#0B1A14", scale="Greens", primary="#2F9E6F",
                   bd="rgba(52,211,153,0.28)",
                   chart=["#2F9E6F", "#34D399", "#A3E635", "#94A3B8", "#FBBF24", "#F87171", "#38BDF8"]),
    "wine": dict(g1="#4A1426", g2="#1F0A12", t1="#FECDD3", t2="#FB7185", accent="#FB7185",
                 bg="#12060B", panel="#1D0C13", scale="Reds", primary="#C2415A",
                 bd="rgba(251,113,133,0.28)",
                 chart=["#C2415A", "#FB7185", "#FBBF24", "#94A3B8", "#A3E635", "#38BDF8", "#A78BFA"]),
    "violet": dict(g1="#2E1A5C", g2="#150C2E", t1="#DDD6FE", t2="#A78BFA", accent="#A78BFA",
                   bg="#0A0618", panel="#130C2A", scale="Purples", primary="#7C5CD6",
                   bd="rgba(167,139,250,0.28)",
                   chart=["#7C5CD6", "#A78BFA", "#38BDF8", "#F472B6", "#FBBF24", "#34D399", "#F87171"]),
}
ACTIVE_THEME = "midnight"
T = THEMES[ACTIVE_THEME]

# ---------------------------------------------------------------------------
# Page setup
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Student Grade Analyzer | AI & ML Track",
    page_icon="🎓",
    layout="wide",
)

# Works on both old and new Streamlit versions (use_container_width -> width)
STRETCH = (
    {"width": "stretch"}
    if "width" in inspect.signature(st.plotly_chart).parameters
    else {"use_container_width": True}
)

st.markdown(
    """<style>
.stApp{background:__BG__;}
[data-testid="stSidebar"]{background:__PANEL__;}
.hero-title{font-size:2.3rem;font-weight:800;line-height:1.2;
  background:linear-gradient(90deg,__T1__,__T2__);
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;}
.hero-sub{color:#94A3B8;margin:4px 0 22px;}
.kpi{background:linear-gradient(135deg,__G1__,__G2__);padding:18px 20px;
  border-radius:16px;color:#fff;box-shadow:0 8px 20px rgba(0,0,0,.35);min-height:112px;border:1px solid __BD__;}
.kpi-title{font-size:.85rem;opacity:.85;}
.kpi-value{font-size:1.8rem;font-weight:700;margin-top:4px;word-break:break-word;}
.kpi-sub{font-size:.8rem;opacity:.8;}
</style>""".replace("__BG__", T["bg"]).replace("__PANEL__", T["panel"])
    .replace("__T1__", T["t1"]).replace("__T2__", T["t2"])
    .replace("__G1__", T["g1"]).replace("__G2__", T["g2"]).replace("__BD__", T.get("bd", "transparent")),
    unsafe_allow_html=True,
)

SAMPLE_NAMES = [
    "Aarav Nair", "Meera Iyer", "Karthik Raj", "Divya Sundar", "Rohan Pillai",
    "Sneha Krishnan", "Vikram Menon", "Anita Das", "Arjun Reddy", "Priya Venkat",
    "Harini S", "Mohammed Faiz", "Lakshmi Narayanan", "Kavya Rao", "Siddharth Jain",
]
CHART_COLORS = T["chart"]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def kpi(col, icon, title, value, sub=""):
    col.markdown(
        f'<div class="kpi"><div class="kpi-title">{icon} {title}</div>'
        f'<div class="kpi-value">{html.escape(str(value))}</div>'
        f'<div class="kpi-sub">{html.escape(sub)}</div></div>',
        unsafe_allow_html=True,
    )


def style_fig(fig, height=340):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=height,
        margin=dict(l=10, r=10, t=50, b=10),
    )
    return fig


def build_df(ranked):
    rows = []
    for rank, s in enumerate(ranked, start=1):
        row = {
            "Rank": rank,
            "Roll No": s["roll_no"],
            "Student Name": s["name"],
            "Total": s["total"],
            "Percentage": s["percentage"],
            "Grade": s["grade"],
            "Status": s["status"],
        }
        for subj in SUBJECTS:
            row[subj] = s["marks"][subj]
        rows.append(row)
    return pd.DataFrame(rows)


def status_style(value):
    if value == "PASS":
        return "background-color:#14532d;color:#86efac;font-weight:600"
    return "background-color:#7f1d1d;color:#fca5a5;font-weight:600"


def risk_reasons(student):
    reasons = []
    if student["status"] == "FAIL":
        reasons.append("Failed: " + ", ".join(student["failed_subjects"]))
    elif student["percentage"] < 50:
        reasons.append("Overall below 50%")
    values = list(student["marks"].values())
    if max(values) - min(values) >= 40:
        reasons.append("Very uneven subject marks")
    return reasons


def radar_chart(student, class_avg):
    cats = SUBJECTS + [SUBJECTS[0]]
    fig = go.Figure()
    fig.add_trace(
        go.Scatterpolar(
            r=[class_avg[s] for s in SUBJECTS] + [class_avg[SUBJECTS[0]]],
            theta=cats,
            name="Class average",
            line=dict(color="#94A3B8", dash="dash"),
        )
    )
    fig.add_trace(
        go.Scatterpolar(
            r=[student["marks"][s] for s in SUBJECTS] + [student["marks"][SUBJECTS[0]]],
            theta=cats,
            fill="toself",
            name=student["name"],
            line=dict(color=T["accent"], width=3),
        )
    )
    fig.update_layout(
        title="Subject Profile",
        polar=dict(radialaxis=dict(range=[0, 100], visible=True), bgcolor="rgba(0,0,0,0)"),
        legend=dict(orientation="h", y=-0.1),
    )
    return style_fig(fig, height=380)


def load_sample():
    rng = random.Random(42)
    start = len(st.session_state.students)
    for i, name in enumerate(SAMPLE_NAMES):
        base = rng.gauss(66, 15)
        marks = {
            subj: float(min(100, max(15, round(base + rng.gauss(0, 9)))))
            for subj in SUBJECTS
        }
        st.session_state.students.append(
            analyze_student(name, f"CS{101 + start + i}", marks)
        )


# ---------------------------------------------------------------------------
# State and header
# ---------------------------------------------------------------------------
if "students" not in st.session_state:
    st.session_state.students = []

st.markdown(
    '<div class="hero-title">📊 Student Academic Performance Analyzer</div>'
    '<div class="hero-sub">AI-powered insights on grades, rankings and student performance</div>',
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("Add Student Record")
    with st.form("student_form", clear_on_submit=True):
        name = st.text_input("Full Name", placeholder="e.g., Aarav Nair")
        roll_no = st.text_input("Roll Number", placeholder="e.g., CS101")

        st.markdown("**Enter Marks (0 – 100)**")
        marks = {}
        for subject in SUBJECTS:
            marks[subject] = st.number_input(
                subject,
                min_value=0.0,
                max_value=100.0,
                value=75.0,
                step=1.0,
            )

        submitted = st.form_submit_button("Analyze & Add", **STRETCH)

    if submitted:
        clean_name = name.strip() or f"Student {len(st.session_state.students) + 1}"
        clean_roll = roll_no.strip().upper() or f"CS{101 + len(st.session_state.students)}"
        record = analyze_student(clean_name, clean_roll, marks)
        st.session_state.students.append(record)
        st.success(f"Added {clean_name} — {record['status']}")
        st.toast(f"{clean_name} added", icon="✅")

    st.divider()
    if st.button("🎲 Load sample data (15 students)", **STRETCH):
        load_sample()
        st.toast("Sample students loaded", icon="🎓")

    if st.session_state.students and st.button("Reset All Data", **STRETCH):
        st.session_state.students = []
        st.rerun()

students = st.session_state.students

# ---------------------------------------------------------------------------
# Empty state
# ---------------------------------------------------------------------------
if not students:
    st.info(
        "Add a student in the left sidebar, or click **Load sample data** "
        "to see the full dashboard instantly."
    )
    st.stop()

# ---------------------------------------------------------------------------
# Data prep
# ---------------------------------------------------------------------------
ranked = rank_students(students)
df = build_df(ranked)
n = len(df)
max_total = ranked[0]["max_total"]
class_avg = round(df["Percentage"].mean(), 2)
pass_rate = round((df["Status"] == "PASS").mean() * 100, 1)
top = ranked[0]
subject_avg = df[SUBJECTS].mean().round(1)

k1, k2, k3, k4 = st.columns(4)
kpi(k1, "👩‍🎓", "Students Evaluated", n)
kpi(k2, "📈", "Class Average", f"{class_avg:.2f}%")
kpi(k3, "✅", "Pass Rate", f"{pass_rate:.1f}%")
kpi(k4, "🏆", "Top Performer", top["name"], f"{top['percentage']:.1f}% • {top['roll_no']}")

st.write("")
tab_overview, tab_card, tab_ai, tab_data = st.tabs(
    ["📊 Overview", "👤 Scorecard", "🤖 AI Insights", "📁 Data"]
)

# ---------------------------------------------------------------------------
# Tab 1: Overview
# ---------------------------------------------------------------------------
with tab_overview:
    st.subheader("🏆 Class Merit Leaderboard")
    view = df[["Rank", "Roll No", "Student Name", "Total", "Percentage", "Grade", "Status"]].copy()
    view["Total"] = view["Total"].map(lambda t: f"{t:.1f}/{max_total}")

    styler = view.style
    apply_map = styler.map if hasattr(styler, "map") else styler.applymap
    styled = apply_map(status_style, subset=["Status"])

    st.dataframe(
        styled,
        column_config={
            "Percentage": st.column_config.ProgressColumn(
                "Percentage (%)", min_value=0, max_value=100, format="%.1f%%"
            ),
        },
        hide_index=True,
        **STRETCH,
    )

    c1, c2 = st.columns(2)
    with c1:
        grade_counts = df.groupby("Grade").size().reset_index(name="Students")
        fig = px.pie(
            grade_counts,
            names="Grade",
            values="Students",
            hole=0.55,
            title="Grade Distribution",
            color_discrete_sequence=CHART_COLORS,
        )
        st.plotly_chart(style_fig(fig), **STRETCH)

    with c2:
        avg_df = subject_avg.reset_index()
        avg_df.columns = ["Subject", "Average"]
        fig = px.bar(
            avg_df,
            x="Subject",
            y="Average",
            text_auto=".1f",
            title="Class Average by Subject",
            color="Average",
            color_continuous_scale=T["scale"],
        )
        fig.update_yaxes(range=[0, 100])
        fig.update_coloraxes(showscale=False)
        fig.add_hline(
            y=PASS_MARK,
            line_dash="dash",
            line_color="#EF4444",
            annotation_text=f"Pass mark {PASS_MARK:.0f}",
        )
        st.plotly_chart(style_fig(fig), **STRETCH)

# ---------------------------------------------------------------------------
# Tab 2: Individual scorecard
# ---------------------------------------------------------------------------
with tab_card:
    st.subheader("📋 Individual Scorecard & Subject Breakdown")
    labels = [f"{s['roll_no']} — {s['name']}" for s in ranked]
    choice = st.selectbox("Select Student", options=labels)
    idx = labels.index(choice)
    selected = ranked[idx]

    left_col, right_col = st.columns([1, 1.4])
    with left_col:
        m1, m2, m3 = st.columns(3)
        m1.metric("Rank", f"#{idx + 1}")
        m2.metric("Percentage", f"{selected['percentage']:.1f}%")
        m3.metric("Grade", selected["grade"])

        st.write(f"**Name:** {selected['name']}")
        st.write(f"**Roll Number:** {selected['roll_no']}")
        st.write(f"**Total Marks:** {selected['total']:.2f} / {selected['max_total']}")

        best = max(selected["marks"], key=selected["marks"].get)
        worst = min(selected["marks"], key=selected["marks"].get)
        st.write(f"**Strongest subject:** {best} ({selected['marks'][best]:.0f})")
        st.write(f"**Needs attention:** {worst} ({selected['marks'][worst]:.0f})")

        if selected["status"] == "PASS":
            st.success("Result: PASS")
        else:
            failed_str = ", ".join(selected["failed_subjects"])
            st.error(f"Result: FAIL (Below {PASS_MARK:.0f} in: {failed_str})")

    with right_col:
        st.plotly_chart(radar_chart(selected, subject_avg), **STRETCH)

# ---------------------------------------------------------------------------
# Tab 3: AI insights
# ---------------------------------------------------------------------------
with tab_ai:
    st.subheader("💡 Auto-Generated Insights")
    strongest_subj = subject_avg.idxmax()
    weakest_subj = subject_avg.idxmin()
    at_risk = [(s, risk_reasons(s)) for s in ranked if risk_reasons(s)]

    st.markdown(
        f"- **Strongest subject for the class:** {strongest_subj} (avg {subject_avg[strongest_subj]:.1f}%)\n"
        f"- **Weakest subject for the class:** {weakest_subj} (avg {subject_avg[weakest_subj]:.1f}%)\n"
        f"- **Top performer:** {top['name']} with {top['percentage']:.1f}%\n"
        f"- **Students needing support:** {len(at_risk)} of {n}"
    )

    st.subheader("⚠️ At-Risk Students")
    if at_risk:
        risk_df = pd.DataFrame(
            [
                {
                    "Roll No": s["roll_no"],
                    "Student Name": s["name"],
                    "Percentage": s["percentage"],
                    "Reason": "; ".join(reasons),
                }
                for s, reasons in at_risk
            ]
        )
        st.dataframe(risk_df, hide_index=True, **STRETCH)
    else:
        st.success("No students are currently flagged as at risk.")

    st.subheader("🧩 Student Groups (K-Means Clustering)")
    if not SKLEARN_OK:
        st.warning("Install scikit-learn to enable this section: pip install scikit-learn")
    elif n < 4:
        st.info("Add at least 4 students (or load sample data) to see clustering.")
    else:
        features = df[SUBJECTS].to_numpy()
        k = 3 if n >= 6 else 2
        km = KMeans(n_clusters=k, n_init=10, random_state=42).fit(features)
        order = df["Percentage"].groupby(km.labels_).mean().sort_values().index.tolist()
        names = (
            ["Needs Support", "Average", "High Performers"]
            if k == 3
            else ["Needs Support", "High Performers"]
        )
        label_map = {cluster: names[i] for i, cluster in enumerate(order)}

        groups = df[["Student Name", "Percentage"]].copy()
        groups["Group"] = [label_map[c] for c in km.labels_]
        coords = PCA(n_components=2).fit_transform(features)
        groups["Pattern 1"] = coords[:, 0]
        groups["Pattern 2"] = coords[:, 1]

        fig = px.scatter(
            groups,
            x="Pattern 1",
            y="Pattern 2",
            color="Group",
            hover_name="Student Name",
            hover_data={"Percentage": True, "Pattern 1": False, "Pattern 2": False},
            title="Students grouped by their subject-mark patterns",
            color_discrete_map={
                "Needs Support": "#EF4444",
                "Average": "#F59E0B",
                "High Performers": "#22C55E",
            },
        )
        fig.update_traces(marker=dict(size=14, line=dict(width=1, color=T["bg"])))
        st.plotly_chart(style_fig(fig, height=400), **STRETCH)
        st.caption(
            "Each dot is a student. K-Means groups students with similar marks across "
            "all subjects, and PCA squeezes those subjects into two axes so we can plot them."
        )

    st.subheader("🔮 Predict a Subject Score (Linear Regression)")
    if not SKLEARN_OK:
        st.warning("Install scikit-learn to enable this section: pip install scikit-learn")
    elif n < 5 or len(SUBJECTS) < 2:
        st.info("Add at least 5 students (or load sample data) to train the model.")
    else:
        target = st.selectbox("Subject to predict", SUBJECTS)
        other = [s for s in SUBJECTS if s != target]
        model = LinearRegression().fit(df[other], df[target])
        r2 = model.score(df[other], df[target])

        cols = st.columns(len(other))
        inputs = [
            cols[i].number_input(
                subj,
                min_value=0.0,
                max_value=100.0,
                value=float(round(df[subj].mean())),
                step=1.0,
                key=f"pred_{target}_{subj}",
            )
            for i, subj in enumerate(other)
        ]
        predicted = float(model.predict(pd.DataFrame([inputs], columns=other))[0])
        predicted = max(0.0, min(100.0, predicted))
        st.metric(f"Predicted {target} marks", f"{predicted:.1f}")
        st.caption(f"Model fit (R²): {r2:.2f}, trained on {n} students. Accuracy improves with more data.")

# ---------------------------------------------------------------------------
# Tab 4: Data and export
# ---------------------------------------------------------------------------
with tab_data:
    st.subheader("📁 Full Records")
    st.dataframe(df, hide_index=True, **STRETCH)
    st.download_button(
        label="⬇️ Download CSV Report",
        data=df.to_csv(index=False),
        file_name="student_performance_report.csv",
        mime="text/csv",
    )
