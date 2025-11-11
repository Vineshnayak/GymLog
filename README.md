# GymLog

A complete project you can push to GitHub. It includes:
- Streamlit web app with CRUD for Members, Trainers, Plans, Sessions
- SQLite database (`gym.db`) with schema & sample data
- Reports: trainer performance, popular plans, member session history
- View & trigger examples
- Clean, beginner‑friendly code structure

## Folder Structure
```
GymLog/
├─ app.py
├─ db.py
├─ schema.sql
├─ sample_data.sql
├─ requirements.txt
└─ README.md
```

## Quick Start
```bash
# 1) Install
pip install -r requirements.txt

# 2) Run
streamlit run app.py
```

## Default DB
The app uses SQLite (`gym.db`) in the project root. On first run, it creates tables and loads sample data.

## Notes
- You can safely delete `gym.db` to reset. The app will rebuild it from `schema.sql` and `sample_data.sql`.
- To adapt for MySQL/PostgreSQL, replace the `sqlite3` connection in `db.py` and adjust SQL as needed.
