import streamlit as st

import database
from notices import CATEGORIES, NoticeBoard
from rag import CampusRAG
from security import RateLimiter, login
from summarize import summarize

st.set_page_config(page_title="CampusRAG", page_icon="🎓")
st.title("🎓 CampusRAG")


@st.cache_resource
def load():
    return CampusRAG(), RateLimiter(), NoticeBoard()


engine, limiter, board = load()

if "user" not in st.session_state:
    with st.form("login"):
        name = st.text_input("Username")
        password = st.text_input("Password", type="password")
        if st.form_submit_button("Log in"):
            role = login(name, password)
            if role:
                st.session_state.update(user=name, role=role)
                st.rerun()
            st.error("Wrong username or password")
    st.stop()

user, role = st.session_state.user, st.session_state.role
st.sidebar.write(f"Logged in as **{user}** ({role})")
if st.sidebar.button("Log out"):
    st.session_state.clear()
    st.rerun()

ask_tab, study_tab, board_tab = st.tabs(["💬 Ask the documents", "📚 Study helper", "📌 Notice board"])

with ask_tab:
    with st.form("ask"):
        question = st.text_input("Ask a question about the college documents")
        sent = st.form_submit_button("Ask")
    if sent:
        if not limiter.allow(user):
            st.warning("Too many questions. Please wait a minute.")
        else:
            with st.spinner("Searching..."):
                result = engine.ask(question, role, user)
            st.text(result["answer"])  # plain text, so no hidden links or HTML
            for source in result["sources"]:
                st.caption("Source: " + source)

with study_tab:
    st.write("Upload your notes or a chapter (PDF) to get a summary, important points "
             "and practice questions.")
    st.caption("Your file is used only for this summary and is not saved. "
               "Do not upload private or confidential files.")
    uploaded = st.file_uploader("Choose a PDF", type="pdf")
    if uploaded and st.button("Summarize"):
        if not limiter.allow(user):
            st.warning("Too many requests. Please wait a minute.")
        else:
            with st.spinner("Reading and summarizing..."):
                out = summarize(uploaded.getvalue(), uploaded.name, user, role)
            if out["status"] == "summarized":
                if out["note"]:
                    st.info(out["note"])
                st.markdown(out["answer"])
                st.download_button("Download summary", out["answer"],
                                   file_name="summary.md")
            else:
                st.error(out["answer"])

with board_tab:
    names = ["🔎 Notices", "🤖 Ask", "📊 My marks", "💬 My feedback"]
    if role == "faculty":
        names.append("🛠️ Faculty tools")
    tabs = dict(zip(names, st.tabs(names)))

    with tabs["🔎 Notices"]:
        col1, col2 = st.columns([2, 1])
        query = col1.text_input("Search notices", placeholder="e.g. exam dates, lab, holidays")
        category = col2.selectbox("Category", ["All"] + CATEGORIES)
        found = board.notices(query, category)
        if not found:
            st.info("No notices found.")
        for cat, title, body, event_date, _ in found:
            with st.container(border=True):
                st.markdown("**" + title.replace("*", "") + "**")
                st.caption(f"{cat}" + (f" · {event_date}" if event_date else ""))
                st.text(body)

    with tabs["🤖 Ask"]:
        with st.form("board_ask"):
            q = st.text_input("Ask the notice board",
                              placeholder="e.g. When does my next exam start? What are my ML marks?")
            go = st.form_submit_button("Ask")
        if go:
            if not limiter.allow(user):
                st.warning("Too many questions. Please wait a minute.")
            else:
                with st.spinner("Checking the notice board..."):
                    reply = board.ask(q, user, role)
                st.text(reply["answer"])

    with tabs["📊 My marks"]:
        rows = board.marks(user)
        if rows:
            st.dataframe([{"Subject": s, "Exam": e, "Score": f"{sc:g}/{mx:g}"}
                          for s, e, sc, mx in rows], hide_index=True)
        else:
            st.info("No marks entered yet.")

    with tabs["💬 My feedback"]:
        rows = board.feedback(user)
        if not rows:
            st.info("No feedback yet.")
        for teacher, comment, created in rows:
            with st.container(border=True):
                st.caption(f"From {teacher} · {created[:10]}")
                st.text(comment)

    if role == "faculty":
        with tabs["🛠️ Faculty tools"]:
            def attempt(action):
                try:
                    action()
                    st.success("Saved.")
                except (ValueError, PermissionError) as error:
                    st.error(str(error))

            with st.expander("Post a notice"):
                with st.form("post_notice", clear_on_submit=True):
                    n_cat = st.selectbox("Category", CATEGORIES)
                    n_title = st.text_input("Title")
                    n_body = st.text_area("Details")
                    n_date = st.text_input("Date (YYYY-MM-DD, optional)")
                    if st.form_submit_button("Post"):
                        attempt(lambda: board.add_notice(user, role, n_cat, n_title, n_body, n_date))

            with st.expander("Enter internal marks"):
                with st.form("add_mark", clear_on_submit=True):
                    m_student = st.selectbox("Student", board.students())
                    m_subject = st.text_input("Subject")
                    m_exam = st.text_input("Exam (e.g. Internal 2)")
                    m_score = st.number_input("Score", min_value=0.0, step=0.5)
                    m_max = st.number_input("Maximum marks", min_value=1.0, value=50.0, step=1.0)
                    if st.form_submit_button("Save marks"):
                        attempt(lambda: board.add_mark(user, role, m_student, m_subject, m_exam, m_score, m_max))

            with st.expander("Write feedback for a student"):
                with st.form("add_feedback", clear_on_submit=True):
                    f_student = st.selectbox("Student", board.students(), key="fb_student")
                    f_comment = st.text_area("Feedback")
                    if st.form_submit_button("Send feedback"):
                        attempt(lambda: board.add_feedback(user, role, f_student, f_comment))

            st.subheader("All marks")
            st.dataframe([{"Student": s, "Subject": sub, "Exam": e, "Score": f"{sc:g}/{mx:g}"}
                          for s, sub, e, sc, mx in board.all_marks(role)], hide_index=True)
            st.subheader("All feedback")
            st.dataframe([{"Student": s, "Teacher": t, "Feedback": c, "Date": d[:10]}
                          for s, t, c, d in board.all_feedback(role)], hide_index=True)

if role == "faculty":
    with st.expander("Audit log"):
        st.dataframe([dict(zip(["time", "user", "role", "question", "status"], r))
                      for r in database.recent()])