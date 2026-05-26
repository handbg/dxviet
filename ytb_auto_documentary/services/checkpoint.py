from core.models import CHECKPOINT_STATES


class CheckpointService:
    def __init__(self, db):
        self.db = db

    def init_project(self, project_id: int):
        for s in CHECKPOINT_STATES:
            self.db.execute('INSERT OR IGNORE INTO checkpoints(project_id,state,done) VALUES(?,?,0)', (project_id, s))

    def mark_done(self, project_id: int, state: str):
        self.db.execute('UPDATE checkpoints SET done=1, updated_at=CURRENT_TIMESTAMP WHERE project_id=? AND state=?', (project_id, state))

    def is_done(self, project_id: int, state: str) -> bool:
        r = self.db.execute('SELECT done FROM checkpoints WHERE project_id=? AND state=?', (project_id, state)).fetchone()
        return bool(r and r['done'])
