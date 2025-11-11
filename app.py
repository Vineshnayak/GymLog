# app.py — Streamlit UI
import streamlit as st
import pandas as pd
from datetime import date
from db import get_conn, ensure_db

st.set_page_config(page_title="GymLog", page_icon="💪", layout="wide")
ensure_db()

st.title("GymLog")

tabs = st.tabs(["Dashboard", "Members", "Trainers", "Plans", "Sessions", "Reports"])

# Helpers
def run_query(query, params=()):
    with get_conn() as conn:
        cur = conn.execute(query, params)
        rows = cur.fetchall()
    return rows

def run_execute(query, params=()):
    with get_conn() as conn:
        conn.execute(query, params)
        conn.commit()

def to_df(rows):
    return pd.DataFrame([dict(r) for r in rows])

# DASHBOARD
with tabs[0]:
    st.subheader("Quick Stats")
    c1, c2, c3, c4 = st.columns(4)
    members = run_query("SELECT COUNT(*) AS cnt FROM Members")[0]["cnt"]
    trainers = run_query("SELECT COUNT(*) AS cnt FROM Trainers")[0]["cnt"]
    plans = run_query("SELECT COUNT(*) AS cnt FROM Plans")[0]["cnt"]
    sessions = run_query("SELECT COUNT(*) AS cnt FROM Sessions")[0]["cnt"]
    c1.metric("Members", members)
    c2.metric("Trainers", trainers)
    c3.metric("Plans", plans)
    c4.metric("Sessions", sessions)

    st.markdown("---")
    st.subheader("Trainer Schedule (Next 30 days)")
    sched = run_query("""
        SELECT trainer, session_date, member, goal
        FROM trainer_schedule
        WHERE date(session_date) >= date('now')
        ORDER BY date(session_date) ASC
    """)
    st.dataframe(to_df(sched))

# MEMBERS
with tabs[1]:
    st.subheader("Manage Members")
    with st.expander("Add Member"):
        name = st.text_input("Name")
        age = st.number_input("Age", min_value=0, value=22)
        join_date = st.date_input("Join Date", value=date.today())
        plans_rows = run_query("SELECT plan_id, plan_name FROM Plans ORDER BY plan_id")
        plan_map = {f"{r['plan_id']} — {r['plan_name']}": r['plan_id'] for r in plans_rows}
        plan_choice = st.selectbox("Plan", list(plan_map.keys()) if plan_map else ["None"])
        if st.button("Add Member"):
            pid = plan_map.get(plan_choice) if plan_map else None
            run_execute("INSERT INTO Members(name, age, join_date, plan_id) VALUES (?, ?, ?, ?)",
                        (name, age, str(join_date), pid))
            st.success("Member added!")

    st.markdown("### Current Members")
    rows = run_query("""
        SELECT m.mid, m.name, m.age, m.join_date, p.plan_name
        FROM Members m LEFT JOIN Plans p ON m.plan_id = p.plan_id
        ORDER BY m.mid
    """)
    df = to_df(rows)
    st.dataframe(df, use_container_width=True)

    st.markdown("### Update / Delete Member")
    if len(df):
        mid = st.selectbox("Select Member ID", df["mid"].tolist())
        new_name = st.text_input("New Name", value=str(df[df["mid"]==mid]["name"].iloc[0]))
        new_age = st.number_input("New Age", value=int(df[df["mid"]==mid]["age"].iloc[0]), min_value=0)
        new_join = st.date_input("New Join Date", value=pd.to_datetime(df[df["mid"]==mid]["join_date"].iloc[0]).date())
        plans_rows = run_query("SELECT plan_id, plan_name FROM Plans ORDER BY plan_id")
        plan_map = {f"{r['plan_id']} — {r['plan_name']}": r['plan_id'] for r in plans_rows}
        plan_choice = st.selectbox("New Plan", list(plan_map.keys()))
        c1, c2 = st.columns(2)
        if c1.button("Update"):
            pid = plan_map.get(plan_choice)
            run_execute("UPDATE Members SET name=?, age=?, join_date=?, plan_id=? WHERE mid=?",
                        (new_name, new_age, str(new_join), pid, mid))
            st.success("Member updated! Trigger may adjust join_date by +1 month when plan changes.")
        if c2.button("Delete", type="primary"):
            run_execute("DELETE FROM Members WHERE mid=?", (mid,))
            st.warning("Member deleted.")

# TRAINERS
with tabs[2]:
    st.subheader("Manage Trainers")
    with st.expander("Add Trainer"):
        tname = st.text_input("Trainer Name")
        spec = st.text_input("Speciality", value="Strength")
        if st.button("Add Trainer"):
            run_execute("INSERT INTO Trainers(name, speciality) VALUES (?, ?)", (tname, spec))
            st.success("Trainer added!")

    trows = run_query("SELECT * FROM Trainers ORDER BY tid")
    tdf = to_df(trows)
    st.dataframe(tdf, use_container_width=True)

    if len(tdf):
        st.markdown("### Update / Delete Trainer")
        tid = st.selectbox("Trainer ID", tdf["tid"].tolist())
        new_tname = st.text_input("New Name", value=str(tdf[tdf["tid"]==tid]["name"].iloc[0]))
        new_spec = st.text_input("New Speciality", value=str(tdf[tdf["tid"]==tid]["speciality"].iloc[0]))
        c1, c2 = st.columns(2)
        if c1.button("Update Trainer"):
            run_execute("UPDATE Trainers SET name=?, speciality=? WHERE tid=?", (new_tname, new_spec, tid))
            st.success("Trainer updated!")
        if c2.button("Delete Trainer", type="primary"):
            run_execute("DELETE FROM Trainers WHERE tid=?", (tid,))
            st.warning("Trainer deleted.")

# PLANS
with tabs[3]:
    st.subheader("Manage Plans")
    with st.expander("Add Plan"):
        pname = st.text_input("Plan Name")
        months = st.number_input("Duration (months)", min_value=1, value=3)
        price = st.number_input("Price", min_value=0, value=3000, step=100)
        if st.button("Add Plan"):
            run_execute("INSERT INTO Plans(plan_name, duration_months, price) VALUES (?, ?, ?)",
                        (pname, months, price))
            st.success("Plan added!")

    prows = run_query("SELECT * FROM Plans ORDER BY plan_id")
    pdf = to_df(prows)
    st.dataframe(pdf, use_container_width=True)

    if len(pdf):
        st.markdown("### Update / Delete Plan")
        plan_id = st.selectbox("Plan ID", pdf["plan_id"].tolist())
        new_pname = st.text_input("New Plan Name", value=str(pdf[pdf["plan_id"]==plan_id]["plan_name"].iloc[0]))
        new_months = st.number_input("New Duration", min_value=1, value=int(pdf[pdf["plan_id"]==plan_id]["duration_months"].iloc[0]))
        new_price = st.number_input("New Price", min_value=0, value=int(pdf[pdf["plan_id"]==plan_id]["price"].iloc[0]), step=100)
        c1, c2 = st.columns(2)
        if c1.button("Update Plan"):
            run_execute("UPDATE Plans SET plan_name=?, duration_months=?, price=? WHERE plan_id=?",
                        (new_pname, new_months, new_price, plan_id))
            st.success("Plan updated!")
        if c2.button("Delete Plan", type="primary"):
            run_execute("DELETE FROM Plans WHERE plan_id=?", (plan_id,))
            st.warning("Plan deleted.")

# SESSIONS
with tabs[4]:
    st.subheader("Schedule Sessions")
    mrows = run_query("SELECT mid, name FROM Members ORDER BY mid")
    trows = run_query("SELECT tid, name FROM Trainers ORDER BY tid")
    if mrows and trows:
        m_map = {f"{r['mid']} — {r['name']}": r['mid'] for r in mrows}
        t_map = {f"{r['tid']} — {r['name']}": r['tid'] for r in trows}
        member_choice = st.selectbox("Member", list(m_map.keys()))
        trainer_choice = st.selectbox("Trainer", list(t_map.keys()))
        sdate = st.date_input("Session Date", value=date.today())
        goal = st.text_input("Goal", value="Endurance")
        if st.button("Add Session"):
            run_execute("INSERT INTO Sessions(mid, tid, session_date, goal) VALUES (?, ?, ?, ?)",
                        (m_map[member_choice], t_map[trainer_choice], str(sdate), goal))
            st.success("Session added!")
    else:
        st.info("Add at least one Member and one Trainer first.")

    st.markdown("### Existing Sessions")
    srows = run_query("""
        SELECT s.sid, s.session_date, m.name AS member, t.name AS trainer, s.goal
        FROM Sessions s
        JOIN Members m ON m.mid = s.mid
        JOIN Trainers t ON t.tid = s.tid
        ORDER BY date(s.session_date) DESC, s.sid DESC
    """)
    sdf = to_df(srows)
    st.dataframe(sdf, use_container_width=True)

# REPORTS
with tabs[5]:
    st.subheader("Reports & Analytics")

    st.markdown("**Trainer Session Count**")
    tcount = run_query("""
        SELECT t.name AS trainer, COUNT(s.sid) AS total_sessions
        FROM Trainers t
        LEFT JOIN Sessions s ON s.tid = t.tid
        GROUP BY t.name
        ORDER BY total_sessions DESC;
    """)
    tdf = to_df(tcount)
    st.dataframe(tdf, use_container_width=True)
    if len(tdf):
        st.bar_chart(tdf.set_index("trainer"))

    st.markdown("---")
    st.markdown("**Most Popular Plans**")
    pcount = run_query("""
        SELECT p.plan_name, COUNT(m.mid) AS member_count
        FROM Plans p
        LEFT JOIN Members m ON p.plan_id = m.plan_id
        GROUP BY p.plan_name
        ORDER BY member_count DESC;
    """)
    pdf = to_df(pcount)
    st.dataframe(pdf, use_container_width=True)
    if len(pdf):
        st.bar_chart(pdf.set_index("plan_name"))

    st.markdown("---")
    st.markdown("**Member Session History**")
    mlist = run_query("SELECT mid, name FROM Members ORDER BY name")
    if mlist:
        m_map = {f"{r['name']} (ID {r['mid']})": r['mid'] for r in mlist}
        pick = st.selectbox("Choose Member", list(m_map.keys()))
        hist = run_query("""
            SELECT s.sid, s.session_date, t.name AS trainer, s.goal
            FROM Sessions s
            JOIN Trainers t ON t.tid = s.tid
            WHERE s.mid = ?
            ORDER BY date(s.session_date) DESC
        """, (m_map[pick],))
        st.dataframe(to_df(hist), use_container_width=True)
    else:
        st.info("No members found.")
