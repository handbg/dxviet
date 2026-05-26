import sqlite3
from pathlib import Path


class Database:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row

    def init(self):
        cur = self.conn.cursor()
        cur.executescript('''
        CREATE TABLE IF NOT EXISTS projects(id INTEGER PRIMARY KEY, name TEXT, topic TEXT, status TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS checkpoints(project_id INTEGER, state TEXT, done INTEGER, updated_at TEXT DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(project_id,state));
        CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT);
        CREATE TABLE IF NOT EXISTS research(project_id INTEGER, payload TEXT);
        CREATE TABLE IF NOT EXISTS assets(project_id INTEGER, type TEXT, path TEXT, meta TEXT);
        CREATE TABLE IF NOT EXISTS footage_cache(id INTEGER PRIMARY KEY, query TEXT, url TEXT, score REAL);
        CREATE TABLE IF NOT EXISTS logs(project_id INTEGER, level TEXT, message TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS batch_jobs(id INTEGER PRIMARY KEY, project_id INTEGER, state TEXT, retry_count INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS templates(name TEXT PRIMARY KEY, payload TEXT);
        CREATE TABLE IF NOT EXISTS title_history(project_id INTEGER, title TEXT, score REAL);
        CREATE TABLE IF NOT EXISTS thumbnail_history(project_id INTEGER, concept TEXT, score REAL);
        CREATE TABLE IF NOT EXISTS render_history(project_id INTEGER, preset TEXT, output TEXT, status TEXT);
        ''')
        self.conn.commit()

    def execute(self, sql: str, params=()):
        cur = self.conn.cursor(); cur.execute(sql, params); self.conn.commit(); return cur
