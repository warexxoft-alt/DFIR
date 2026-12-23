import html

import streamlit as st

CSS = """<style>
.stApp{background:radial-gradient(1200px 600px at 85% -10%,#123a52 0%,transparent 60%),
 radial-gradient(900px 500px at -10% 110%,#2a1a55 0%,transparent 60%),#0b1020}
[data-testid="stSidebar"]{background:#0d1428;border-right:1px solid #1f2a47}
h1,h2,h3{letter-spacing:-.01em}
.hero{padding:1.4rem 1.6rem;border:1px solid #24406a;border-radius:16px;margin-bottom:1rem;
 background:linear-gradient(120deg,rgba(34,211,238,.14),rgba(139,92,246,.14))}
.hero h1{margin:0;font-size:1.7rem;padding:0}.hero p{margin:.35rem 0 0;color:#a9b6d3}
[data-testid="stMetric"]{background:#121a30;border:1px solid #223054;border-radius:14px;padding:.8rem 1rem}
div[data-testid="stVerticalBlockBorderWrapper"]{border-radius:14px}
.stButton>button,.stDownloadButton>button,.stFormSubmitButton>button{border-radius:10px;font-weight:600}
.pill{display:inline-block;padding:.15rem .6rem;border-radius:99px;border:1px solid #2b4a75;
 font-size:.78rem;color:#7dd3fc;margin-right:.35rem}
.timer{font:700 1.6rem ui-monospace,monospace;text-align:center;border-radius:12px;padding:.45rem;
 border:1px solid #24406a;background:#0f172c}
.timer.warn{color:#fbbf24;border-color:#fbbf24}.timer.over{color:#f87171;border-color:#f87171}
</style>"""


def apply():
    st.markdown(CSS, unsafe_allow_html=True)


def hero(title, subtitle=""):
    st.markdown(f'<div class="hero"><h1>{html.escape(title)}</h1><p>{html.escape(subtitle)}</p></div>',
                unsafe_allow_html=True)


def pills(*items):
    st.markdown("".join(f'<span class="pill">{html.escape(str(i))}</span>' for i in items), unsafe_allow_html=True)


def table(user, data):
    """Interactive grid (with its download button) for administrators only; plain table for everyone else."""
    if user["role"] == "admin":
        st.dataframe(data, hide_index=True, width="stretch")
    else:
        shown = data.astype(object)
        for c in data.select_dtypes("number").columns:
            shown[c] = data[c].map(lambda v: "" if v != v else f"{v:g}")
        st.table(shown.fillna(""), hide_index=True)
