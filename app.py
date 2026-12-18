import html
import inspect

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


st.set_page_config(
    page_title="Student Grade Analyzer | AI & ML Track",
    page_icon="📊",
    layout="wide",
)


STRETCH = (
    {"width": "stretch"}
    if "width" in inspect.signature(st.plotly_chart).parameters
    else {"use_container_width": True}
)

NAVY = "#1E2A5A"
BLUE = "#2F6FDE"
DONUT_COLORS = ["#0B4A9E", "#4C9BE8", "#A9C9F5", "#3CC4E0", "#1E8FD6", "#7FB3F0", "#C9DDF8"]

st.markdown(
    """<style>
.stApp{background:linear-gradient(135deg,#E6EFFE 0%,#F5F9FF 45%,#FCEFF7 100%);}
[data-testid="stHeader"]{background:transparent;}
[data-testid="stSidebar"]{background:#F1F6FE;}
.block-container,[data-testid="stMainBlockContainer"]{max-width:1280px;margin:16px auto;padding:30px 34px 40px !important;background:radial-gradient(700px 300px at 0% 0%,#DCE9FF 0%,rgba(220,233,255,0) 70%),radial-gradient(700px 300px at 100% 0%,#E5EDFF 0%,rgba(229,237,255,0) 70%),#FAFCFF;border:1px solid #D9E4F8;border-radius:26px;box-shadow:0 24px 60px rgba(37,99,235,.14);position:relative;overflow:visible !important;flex-shrink:0 !important;height:auto !important;min-height:0 !important;}
.block-container::after,[data-testid="stMainBlockContainer"]::after{content:"";position:absolute;left:0;right:0;bottom:0;height:7px;border-radius:0 0 26px 26px;background:linear-gradient(90deg,#F9A8D4,#C4B5FD,#93C5FD);}
.hero{display:flex;align-items:center;gap:14px;margin:0 0 20px;}
.hero-title{font-size:1.8rem;font-weight:800;line-height:1.2;color:#1E2A5A;}
.hero-sub{color:#5B6B86;font-size:.95rem;margin-top:2px;}
.kpi{display:flex;align-items:center;gap:14px;background:#FFFFFF;border:1px solid #E1E9F7;border-radius:16px;padding:16px 20px;box-shadow:0 6px 20px rgba(37,99,235,.08);min-height:114px;box-sizing:border-box;}
.kpi-icon{flex:none;display:flex;align-items:center;justify-content:center;}
.kpi-title{font-size:.82rem;color:#475569;}
.kpi-value{font-size:1.7rem;font-weight:800;color:#1E2A5A;line-height:1.2;}
.kpi-sub{font-size:.78rem;color:#64748B;}
.card-title{font-size:1.05rem;font-weight:700;color:#1E2A5A;margin:2px 0 10px;}
[data-testid="stVerticalBlockBorderWrapper"]{background:#FFFFFF;border:1px solid #E1E9F7 !important;border-radius:16px;box-shadow:0 6px 20px rgba(37,99,235,.08);}
[data-testid="stTabs"] [role="tablist"],.stTabs [role="tablist"]{gap:8px;border-bottom:none !important;box-shadow:none !important;background:transparent;}
[data-testid="stTabs"] [data-baseweb="tab-border"],[data-testid="stTabs"] [data-baseweb="tab-highlight"],.stTabs [data-baseweb="tab-border"],.stTabs [data-baseweb="tab-highlight"]{display:none !important;}
[data-testid="stTabs"] button[role="tab"],.stTabs button[role="tab"]{height:38px;border-radius:999px;padding:0 22px;background:transparent;border-bottom:none !important;box-shadow:none !important;}
[data-testid="stTabs"] button[role="tab"] *,.stTabs button[role="tab"] *{color:#1E2A5A !important;font-weight:600;}
[data-testid="stTabs"] button[role="tab"][aria-selected="true"],.stTabs button[role="tab"][aria-selected="true"]{background:#2F6FDE !important;}
[data-testid="stTabs"] button[role="tab"][aria-selected="true"] *,.stTabs button[role="tab"][aria-selected="true"] *{color:#FFFFFF !important;}
.donut-legend{display:flex;flex-wrap:wrap;gap:16px;font-size:.88rem;font-weight:600;color:#1E2A5A;margin:0 0 4px;}
.donut-legend span{display:flex;align-items:center;gap:6px;}
.donut-legend i{width:12px;height:12px;border-radius:3px;display:block;}
.lb-wrap{max-height:330px;overflow-y:auto;}
table.lb{width:100%;border-collapse:collapse;font-size:.86rem;color:#1E2A5A;}
table.lb th{position:sticky;top:0;background:#FFFFFF;text-align:left;font-weight:500;color:#64748B;padding:8px 8px;border-bottom:1px solid #E1E9F7;}
table.lb td{padding:9px 8px;border-bottom:1px solid #EEF2FA;white-space:nowrap;}
table.lb tbody tr:nth-child(odd){background:#F6F9FF;}
.pbar{display:inline-block;width:64px;height:6px;border-radius:3px;background:#DCE6F7;vertical-align:middle;margin-right:8px;overflow:hidden;}
.pfill{display:block;height:100%;background:#2F6FDE;border-radius:3px;}
.pval{font-size:.8rem;color:#475569;}
.pill{display:inline-block;padding:2px 10px;border-radius:6px;font-size:.72rem;font-weight:700;}
.pill.ok{background:#DCFCE7;color:#15803D;}
.pill.bad{background:#FEE2E2;color:#B91C1C;}
[data-testid="stMetric"]{background:#F3F7FE;border-radius:12px;padding:10px 12px;}
[data-testid="stSidebar"] h1,[data-testid="stSidebar"] h2,[data-testid="stSidebar"] h3,[data-testid="stSidebar"] label,[data-testid="stSidebar"] [data-testid="stWidgetLabel"] *,[data-testid="stSidebar"] [data-testid="stForm"] [data-testid="stMarkdownContainer"] p{color:#1E2A5A !important;}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] *{color:#64748B !important;}
[data-testid="stMain"] h1,[data-testid="stMain"] h2,[data-testid="stMain"] h3,[data-testid="stMain"] h4,[data-testid="stMain"] [data-testid="stWidgetLabel"] *,[data-testid="stMain"] [data-testid="stCaptionContainer"] *{color:#1E2A5A !important;}
[data-testid="stMain"] [data-testid="stMarkdownContainer"] li,[data-testid="stMain"] [data-testid="stMarkdownContainer"] strong{color:#1E2A5A !important;}
[data-testid="stToolbar"] button,[data-testid="stToolbar"] a,[data-testid="stToolbar"] span{color:#1E2A5A !important;}
[data-testid="stForm"]{border-color:#D5DFF2 !important;background:#FFFFFF;border-radius:14px;}
input,textarea,[data-baseweb="input"],[data-baseweb="base-input"],[data-baseweb="select"] > div{background:#FFFFFF !important;color:#1E2A5A !important;border-color:#D5DFF2 !important;}
[data-baseweb="select"] *{color:#1E2A5A !important;}
input::placeholder{color:#94A3B8 !important;}
[data-testid="stNumberInputStepUp"],[data-testid="stNumberInputStepDown"]{background:#F1F6FE !important;color:#1E2A5A !important;}
[data-testid="stNumberInputStepUp"] svg,[data-testid="stNumberInputStepDown"] svg{fill:#1E2A5A !important;}
[data-baseweb="popover"] ul,[data-baseweb="popover"] [data-baseweb="menu"]{background:#FFFFFF !important;}
[data-baseweb="popover"] li,[data-baseweb="popover"] li *{color:#1E2A5A !important;}
button[data-testid^="stBaseButton-primary"]{background:#2F6FDE !important;border:1px solid #2F6FDE !important;}
button[data-testid^="stBaseButton-primary"] *{color:#FFFFFF !important;}
button[data-testid^="stBaseButton-secondary"]{background:#FFFFFF !important;border:1px solid #D5DFF2 !important;}
button[data-testid^="stBaseButton-secondary"] *{color:#1E2A5A !important;}
[data-testid="stMetricLabel"] *,[data-testid="stMetricValue"] *{color:#1E2A5A !important;}
.empty-note{background:#EAF1FF;border:1px solid #D5E3FB;color:#1E2A5A;border-radius:12px;padding:16px 20px;font-size:.95rem;}
</style>""",
    unsafe_allow_html=True,
)


SAMPLE_STUDENTS = [
    ("Meera Iyer", "CS102", 91.2, "high"),
    ("Arjun Reddy", "CS108", 90.6, "high"),
    ("Aarav Nair", "CS101", 89.8, "high"),
    ("Rohan Pillai", "CS105", 88.4, "high"),
    ("Karthik Raj", "CS103", 74.8, "mid"),
    ("Divya Sundar", "CS104", 73.6, "mid"),
    ("Sneha Krishnan", "CS106", 72.4, "mid"),
    ("Vikram Menon", "CS107", 71.3, "mid"),
    ("Anita Das", "CS109", 70.0, "mid"),
    ("Priya Venkat", "CS110", 59.6, "low"),
    ("Harini S", "CS111", 58.4, "low"),
    ("Mohammed Faiz", "CS112", 57.2, "low"),
    ("Lakshmi Narayanan", "CS113", 49.6, "low"),
    ("Siddharth Jain", "CS115", 48.4, "low"),
    ("Kavya Rao", "CS114", 38.2, "fail"),
]
SPREADS = {
    "high": [4, 6, -5, 1, -6],
    "mid": [6, 10, -8, 2, -10],
    "low": [3, 5, -4, 1, -5],
    "fail": [-8, 7, -10, 12, -1],
}


def svg(paths, size=34, color=BLUE, width=2):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="{width}" '
        f'stroke-linecap="round" stroke-linejoin="round">{paths}</svg>'
    )


ICON_CAP = (
    '<path d="M21.42 10.922a1 1 0 0 0-.019-1.838L12.83 5.18a2 2 0 0 0-1.66 0L2.6 9.08a1 1 0 0 0 0 1.832l8.57 3.908a2 2 0 0 0 1.66 0z"/>'
    '<path d="M22 10v6"/><path d="M6 12.5V16a6 3 0 0 0 12 0v-3.5"/>'
)
ICON_USERS = (
    '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/>'
    '<path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>'
)
ICON_CHART = '<path d="M3 3v18h18"/><path d="M18 17V9"/><path d="M13 17V5"/><path d="M8 17v-3"/>'
ICON_CHECK = '<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>'
ICON_TROPHY = (
    '<path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"/><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/>'
    '<path d="M4 22h16"/><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"/>'
    '<path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22"/>'
    '<path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"/>'
)



def kpi(col, icon_paths, title, value, sub=""):
    sub_html = f'<div class="kpi-sub">{html.escape(sub)}</div>' if sub else ""
    col.markdown(
        f'<div class="kpi"><div class="kpi-icon">{svg(icon_paths)}</div>'
        f'<div><div class="kpi-title">{title}</div>'
        f'<div class="kpi-value">{html.escape(str(value))}</div>{sub_html}</div></div>',
        unsafe_allow_html=True,
    )


def note(text):
    st.markdown(f'<div class="empty-note">{text}</div>', unsafe_allow_html=True)


def card_title(text):
    st.markdown(f'<div class="card-title">{text}</div>', unsafe_allow_html=True)


def style_fig(fig, height=320):
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=height,
        margin=dict(l=10, r=10, t=30, b=10),
        font=dict(color=NAVY),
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


def leaderboard_html(ranked):
    rows = []
    for rank, s in enumerate(ranked, start=1):
        pct = s["percentage"]
        pill = (
            '<span class="pill ok">PASS</span>'
            if s["status"] == "PASS"
            else '<span class="pill bad">FAIL</span>'
        )
        rows.append(
            f"<tr><td>{rank}</td><td>{html.escape(str(s['roll_no']))}</td>"
            f"<td>{html.escape(str(s['name']))}</td>"
            f'<td><span class="pbar"><span class="pfill" style="width:{max(0, min(pct, 100)):.0f}%"></span></span>'
            f'<span class="pval">{pct:.1f}%</span></td>'
            f"<td>{html.escape(str(s['grade']))}</td><td>{pill}</td></tr>"
        )
    return (
        '<div class="lb-wrap"><table class="lb"><thead><tr><th>Rank</th><th>Roll No</th>'
        "<th>Name</th><th>Percentage</th><th>Grade</th><th>Status</th></tr></thead><tbody>"
        + "".join(rows)
        + "</tbody></table></div>"
    )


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
            fillcolor="rgba(47,111,222,0.15)",
            name=student["name"],
            line=dict(color=BLUE, width=3),
        )
    )
    fig.update_layout(
        polar=dict(radialaxis=dict(range=[0, 100], visible=True), bgcolor="rgba(0,0,0,0)"),
        legend=dict(orientation="h", y=-0.1),
    )
    return style_fig(fig, height=360)


def load_sample():
    """Add the 15 demo students (skips any that are already loaded)."""
    existing = {s["roll_no"] for s in st.session_state.students}
    count = len(SUBJECTS)
    for name, roll, pct, kind in SAMPLE_STUDENTS:
        if roll in existing:
            continue
        base = [SPREADS[kind][i % 5] for i in range(count)]
        mean = sum(base) / count
        offsets = [b - mean for b in base]
        values = [round(pct + o, 1) for o in offsets[:-1]]
        values.append(round(pct * count - sum(values), 1))
        marks = {subj: float(v) for subj, v in zip(SUBJECTS, values)}
        st.session_state.students.append(analyze_student(name, roll, marks))



if "students" not in st.session_state:
    st.session_state.students = []

st.markdown(
    f'<div class="hero"><div>{svg(ICON_CAP, 50, "#1E2A5A", 1.8)}</div>'
    '<div><div class="hero-title">Student Academic Performance Analyzer</div>'
    '<div class="hero-sub">AI-powered insights on grades, rankings and student performance</div>'
    "</div></div>",
    unsafe_allow_html=True,
)


with st.sidebar:
    st.header("Add Student Record")
    with st.form("student_form", clear_on_submit=True):
        name = st.text_input("Full Name", placeholder="Enter student name")
        roll_no = st.text_input("Roll Number", placeholder="Enter Roll no (e.g., CS101)")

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

        submitted = st.form_submit_button("Analyze & Add", type="primary", **STRETCH)

    if submitted:
        clean_name = name.strip() or f"Student {len(st.session_state.students) + 1}"
        clean_roll = roll_no.strip().upper() or f"CS{101 + len(st.session_state.students)}"
        record = analyze_student(clean_name, clean_roll, marks)
        st.session_state.students.append(record)
        st.success(f"Added {clean_name} — {record['status']}")

    st.divider()
    if st.button("Load sample data (15 students)", **STRETCH):
        load_sample()

    if st.session_state.students and st.button("Reset All Data", **STRETCH):
        st.session_state.students = []
        st.rerun()

    if (st.get_option("theme.base") or "") != "light":
        st.caption(
            "Tip: copy config.toml into a folder named .streamlit next to app.py "
            "and restart the app to get the exact colors."
        )

students = st.session_state.students


if not students:
    note(
        "Add a student in the left sidebar, or click <b>Load sample data</b> "
        "to see the full dashboard instantly."
    )
    st.stop()

ranked = rank_students(students)
df = build_df(ranked)
n = len(df)
class_avg = round(df["Percentage"].mean(), 2)
pass_rate = round((df["Status"] == "PASS").mean() * 100, 1)
top = ranked[0]
subject_avg = df[SUBJECTS].mean().round(1)

k1, k2, k3, k4 = st.columns(4)
kpi(k1, ICON_USERS, "Students evaluated", n)
kpi(k2, ICON_CHART, "Class average", f"{class_avg:.2f}%")
kpi(k3, ICON_CHECK, "Pass rate", f"{pass_rate:.1f}%")
kpi(k4, ICON_TROPHY, "Top performer", top["name"], f"{top['percentage']:.1f}% • {top['roll_no']}")

st.write("")
tab_overview, tab_card, tab_ai, tab_data = st.tabs(["Overview", "Scorecard", "AI Insights", "Data"])

with tab_overview:
    c_left, c_mid, c_right = st.columns([1.5, 1, 1.1])

    with c_left:
        with st.container(border=True):
            card_title("Class merit leaderboard")
            st.markdown(leaderboard_html(ranked), unsafe_allow_html=True)

    with c_mid:
        with st.container(border=True):
            card_title("Grade distribution")
            grade_counts = df.groupby("Grade").size().reset_index(name="Students")
            colors = [DONUT_COLORS[i % len(DONUT_COLORS)] for i in range(len(grade_counts))]
            legend = "".join(
                f'<span><i style="background:{c}"></i>{html.escape(str(g))} {cnt}</span>'
                for c, g, cnt in zip(colors, grade_counts["Grade"], grade_counts["Students"])
            )
            st.markdown(f'<div class="donut-legend">{legend}</div>', unsafe_allow_html=True)
            fig = go.Figure(
                go.Pie(
                    labels=grade_counts["Grade"],
                    values=grade_counts["Students"],
                    hole=0.58,
                    sort=False,
                    direction="clockwise",
                    rotation=0,
                    textinfo="none",
                    marker=dict(colors=colors, line=dict(color="#FFFFFF", width=3)),
                    hovertemplate="Grade %{label}: %{value} students<extra></extra>",
                )
            )
            fig.update_layout(showlegend=False)
            st.plotly_chart(style_fig(fig, height=300), **STRETCH)

    with c_right:
        with st.container(border=True):
            card_title("Class average by subject")
            avg_df = subject_avg.reset_index()
            avg_df.columns = ["Subject", "Average"]
            fig = px.bar(avg_df, x="Subject", y="Average", color_discrete_sequence=[BLUE])
            fig.update_yaxes(range=[0, 100], dtick=10, title=None)
            fig.update_xaxes(title=None)
            fig.add_hline(
                y=PASS_MARK,
                line_dash="dash",
                line_color="#EF4444",
                annotation_text=f"Pass mark {PASS_MARK:.0f}",
                annotation_position="top left",
                annotation_font_color="#EF4444",
            )
            st.plotly_chart(style_fig(fig, height=330), **STRETCH)


with tab_card:
    with st.container(border=True):
        card_title("Individual scorecard & subject breakdown")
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


with tab_ai:
    strongest_subj = subject_avg.idxmax()
    weakest_subj = subject_avg.idxmin()
    at_risk = [(s, risk_reasons(s)) for s in ranked if risk_reasons(s)]

    a1, a2 = st.columns(2)
    with a1:
        with st.container(border=True):
            card_title("Auto-generated insights")
            st.markdown(
                f"- **Strongest subject for the class:** {strongest_subj} (avg {subject_avg[strongest_subj]:.1f}%)\n"
                f"- **Weakest subject for the class:** {weakest_subj} (avg {subject_avg[weakest_subj]:.1f}%)\n"
                f"- **Top performer:** {top['name']} with {top['percentage']:.1f}%\n"
                f"- **Students needing support:** {len(at_risk)} of {n}"
            )
    with a2:
        with st.container(border=True):
            card_title("At-risk students")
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
                st.dataframe(risk_df, hide_index=True, height=170, **STRETCH)
            else:
                st.success("No students are currently flagged as at risk.")

    with st.container(border=True):
        card_title("Student groups (K-Means clustering)")
        if not SKLEARN_OK:
            st.warning("Install scikit-learn to enable this section: pip install scikit-learn")
        elif n < 4:
            note("Add at least 4 students (or load sample data) to see clustering.")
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
                color_discrete_map={
                    "Needs Support": "#EF4444",
                    "Average": "#F59E0B",
                    "High Performers": BLUE,
                },
            )
            fig.update_traces(marker=dict(size=14, line=dict(width=1, color="#FFFFFF")))
            st.plotly_chart(style_fig(fig, height=360), **STRETCH)
            st.caption(
                "Each dot is a student. K-Means groups students with similar marks across "
                "all subjects, and PCA squeezes those subjects into two axes so we can plot them."
            )

    with st.container(border=True):
        card_title("Predict a subject score (linear regression)")
        if not SKLEARN_OK:
            st.warning("Install scikit-learn to enable this section: pip install scikit-learn")
        elif n < 5 or len(SUBJECTS) < 2:
            note("Add at least 5 students (or load sample data) to train the model.")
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


with tab_data:
    with st.container(border=True):
        card_title("Full records")
        st.dataframe(df, hide_index=True, **STRETCH)
        st.download_button(
            label="Download CSV Report",
            data=df.to_csv(index=False),
            file_name="student_performance_report.csv",
            mime="text/csv",
        )
