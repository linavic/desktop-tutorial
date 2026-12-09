"""SQLite storage: seen messages (no double work) and found leads."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

DDL = """
CREATE TABLE IF NOT EXISTS seen (
    chat TEXT, msg_id INTEGER, PRIMARY KEY (chat, msg_id)
);
CREATE TABLE IF NOT EXISTS state (
    chat TEXT PRIMARY KEY, last_id INTEGER
);
CREATE TABLE IF NOT EXISTS pending (
    chat TEXT, msg_id INTEGER, msg_json TEXT, PRIMARY KEY (chat, msg_id)
);
CREATE TABLE IF NOT EXISTS leads (
    chat TEXT, msg_id INTEGER, group_title TEXT, date TEXT, text TEXT, language TEXT,
    author_name TEXT, author_username TEXT, author_id INTEGER,
    message_link TEXT, dm_link TEXT, result_json TEXT, found_at TEXT DEFAULT (datetime('now')),
    PRIMARY KEY (chat, msg_id)
);
"""


class Store:
    def __init__(self, path: str | Path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(str(path))
        self.db.row_factory = sqlite3.Row
        self.db.executescript(DDL)

    def last_id(self, chat: str) -> int:
        row = self.db.execute("SELECT last_id FROM state WHERE chat=?", (chat,)).fetchone()
        return row["last_id"] if row else 0

    def set_last_id(self, chat: str, last_id: int) -> None:
        self.db.execute(
            "INSERT INTO state(chat,last_id) VALUES(?,?) ON CONFLICT(chat) DO UPDATE SET last_id=max(last_id, excluded.last_id)",
            (chat, last_id))
        self.db.commit()

    def mark_seen(self, chat: str, msg_id: int) -> bool:
        """Returns False if the message was already processed."""
        cur = self.db.execute("INSERT OR IGNORE INTO seen VALUES(?,?)", (chat, msg_id))
        self.db.commit()
        return cur.rowcount == 1

    def add_pending(self, msg: dict) -> None:
        """A candidate whose classification failed; retried on the next scan."""
        self.db.execute("INSERT OR REPLACE INTO pending VALUES(?,?,?)",
                        (msg["chat"], msg["msg_id"], json.dumps(msg, ensure_ascii=False)))
        self.db.commit()

    def pop_pending(self) -> list[dict]:
        rows = self.db.execute("SELECT msg_json FROM pending").fetchall()
        self.db.execute("DELETE FROM pending")
        self.db.commit()
        return [json.loads(r["msg_json"]) for r in rows]

    def add_lead(self, lead: dict, result: dict) -> None:
        self.db.execute(
            "INSERT OR REPLACE INTO leads(chat,msg_id,group_title,date,text,language,author_name,author_username,"
            "author_id,message_link,dm_link,result_json) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
            (lead["chat"], lead["msg_id"], lead["group_title"], lead["date"], lead["text"], lead["language"],
             lead.get("author_name", ""), lead.get("author_username", ""), lead.get("author_id"),
             lead.get("message_link", ""), lead.get("dm_link", ""), json.dumps(result, ensure_ascii=False)))
        self.db.commit()

    def leads(self) -> list[dict]:
        rows = self.db.execute("SELECT * FROM leads ORDER BY date DESC").fetchall()
        out = []
        for r in rows:
            d = dict(r)
            d["result"] = json.loads(d.pop("result_json") or "{}")
            out.append(d)
        return out
