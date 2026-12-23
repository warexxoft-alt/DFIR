import plotly.express as px
import streamlit as st

from dfir import content, db, policy, reports, theme

NAMES = {"quiz": "Quizzes", "exercise": "Written exercises", "check": "Quick checks", "lab": "Labs", "drill": "Drills"}


def _totals():
    from dfir import checks
    c = content.load()
    return {"quiz": len(c["quizzes"]), "exercise": len(c["exercises"]), "check": len(checks.CHECKS), "lab": len(c["labs"])}


def dashboard(user):
    theme.hero(f"Welcome, {user['full_name']}", f"{user['user_code']} · {user['role'].title()}")
    df = reports.results(user["id"])
    best = reports.best_marked(df)
    a, b, c, d = st.columns(4)
    a.metric("Attempts", len(df))
    b.metric("Marks earned", f"{best['Score'].sum():g}")
    c.metric("Average score", f"{best['Percent'].mean():.0f}%" if len(best) else "n/a")
    d.metric("Awaiting marking", int((df["Status"] == "awaiting").sum()))
    for a in db.rows("SELECT title,item_type FROM attempts WHERE user_id=? AND status='open'", (user["id"],)):
        st.warning(f"In progress: {a['title']} ({NAMES[a['item_type']]}). The clock is running.")
    st.subheader("Course completion")
    for kind, total in _totals().items():
        done = df[(df["Type"] == kind) & (df["Status"] != "open")]["Item"].nunique()
        st.progress(done / total, text=f"{NAMES[kind]}: {done} of {total}")


def my_progress(user):
    theme.hero("Progress and results", "Track scores over time and download your assessment record.")
    df = reports.results(user["id"])
    if df.empty:
        st.info("No attempts yet. Start with a quiz or a skill drill.")
        return
    best = reports.best_marked(df)
    if len(best):
        g = best.groupby("Type", as_index=False)["Percent"].mean()
        left, right = st.columns(2)
        fig = px.bar(g, x="Type", y="Percent", range_y=[0, 100], title="Average best score (%)")
        cfg = {} if user["role"] == "admin" else {"displayModeBar": False, "staticPlot": True}
        left.plotly_chart(fig, width="stretch", config=cfg)
        t = df[df["Status"] == "marked"].sort_values("Submitted")
        right.plotly_chart(px.line(t, x="Submitted", y="Percent", color="Type", markers=True,
                                   range_y=[0, 105], title="Scores over time"), width="stretch", config=cfg)
    theme.table(user, df.drop(columns=["Name"]))
    if not policy.can_download(user["id"]):
        st.caption("Downloads are restricted by the administrator. Ask for an official copy of your results.")
        return
    stem = f"results_{user['user_code']}"
    title = f"DFIR assessment record: {user['full_name']}"
    for col, (fmt, label) in zip(st.columns(3), [("pdf", "⬇ PDF report"), ("xlsx", "⬇ Excel"), ("csv", "⬇ CSV")]):
        col.download_button(label, lambda fmt=fmt: reports.export(user["id"], df, fmt, title), f"{stem}.{fmt}",
                            width="stretch")
