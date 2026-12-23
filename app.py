"""DFIR Academy: streamlit run app.py"""
import os
import time
from functools import partial

import streamlit as st

from dfir import assessment, crypto, db, guard, security, theme
from views import activities, auth, learn, progress, staff

st.set_page_config(page_title="DFIR Academy", page_icon="🔎", layout="wide")


@st.cache_resource
def boot():
    db.init()
    # Optional first administrator for hosted deployments (set as environment secrets, then remove).
    name, pw = os.environ.get("DFIR_ADMIN_USER"), os.environ.get("DFIR_ADMIN_PASSWORD")
    if name and pw and not db.row("SELECT 1 x FROM users WHERE role='admin'"):
        security.register(name, "Platform Administrator", f"{name}@localhost.local", pw, role="admin", status="active")


def page(fn, user, title, icon, url, default=False):
    return st.Page(partial(fn, user), title=title, icon=icon, url_path=url, default=default)


def main():
    try:
        boot()
    except crypto.KeyProblem as e:
        st.error(str(e))
        st.stop()
    theme.apply()
    s = st.session_state
    user = None
    if "uid" in s:
        if time.time() - s.get("seen", time.time()) > security.IDLE_SECONDS:
            s.clear()
            st.info("Signed out after 30 minutes of inactivity. Saved answers are kept.")
        else:
            user = security.current_user(s["uid"], s["ver"])
            if not user:
                s.clear()
    guard.apply(user)
    if not user:
        st.navigation([st.Page(auth.show, title="Sign in")], position="hidden").run()
        return
    s["seen"] = time.time()
    if user["must_change"]:
        auth.password(user, forced=True)
        return
    assessment.expire(user["id"])
    if "flash" in s:
        st.warning(s.pop("flash"))

    pages = {
        "Home": [page(progress.dashboard, user, "Dashboard", "🏠", "home", True),
                 page(progress.my_progress, user, "Progress and results", "📈", "progress")],
        "Learn": [page(learn.notes, user, "Lecture notes", "📚", "notes"),
                  page(learn.toolbox, user, "Evidence toolbox", "🧰", "toolbox")],
        "Practise": [page(activities.quizzes, user, "Quizzes", "❓", "quizzes"),
                     page(activities.exercises, user, "Exercises", "📝", "exercises"),
                     page(activities.labs, user, "Labs", "🧪", "labs"),
                     page(activities.skill_drills, user, "Skill drills", "⚡", "drills")],
    }
    if user["role"] in ("instructor", "admin"):
        pages["Teach"] = [page(staff.marking, user, "Marking", "✅", "marking"),
                          page(staff.gradebook, user, "Gradebook", "📊", "gradebook")]
    if user["role"] == "admin":
        pages["Admin"] = [page(staff.admin, user, "Users and audit", "🛡️", "admin")]
    pages["Account"] = [page(auth.password, user, "Password", "🔑", "account")]
    nav = st.navigation(pages)
    with st.sidebar:
        st.caption(f"Signed in as {user['username']} ({user['role']})")
        if st.button("Sign out", width="stretch"):
            security.audit(user["id"], "logout")
            s.clear()
            st.rerun()
    nav.run()


main()
