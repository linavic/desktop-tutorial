from pathlib import Path

import yaml

from leadradar import websearch
from leadradar.__main__ import run_web
from leadradar.classifier import Classifier
from leadradar.store import Store

HERE = Path(__file__).resolve().parent.parent
CFG = yaml.safe_load((HERE / "config.example.yaml").read_text(encoding="utf-8"))

FAKE = [
    {"url": "https://www.tapuz.co.il/forums/thread/1", "title": "ממליצות על קוסמטיקאית לבוטוקס בנתניה?",
     "content": "בנות, מחפשת מישהי טובה לבוטוקס, פעם ראשונה"},
    {"url": "https://clinic.example/botox", "title": "בוטוקס בנתניה – מבצע",
     "content": "מבצע בוטוקס רק החודש, קבעו תור"},
]


def test_web_results_flow(monkeypatch, tmp_path):
    monkeypatch.setenv("TAVILY_API_KEY", "x")
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setattr(websearch, "_search", lambda *a, **k: FAKE)
    cfg = {**CFG, "web": {"queries": ["q1", "q2"]}}
    store = Store(tmp_path / "t.db")
    stats = {"seen": 0, "candidates": 0, "leads": 0}
    run_web(cfg, store, Classifier(cfg), stats)
    assert stats["seen"] == 2          # duplicates across queries are dropped
    leads = [l for l in store.leads() if l["result"]["is_lead"]]
    assert [l["message_link"] for l in leads] == ["https://www.tapuz.co.il/forums/thread/1"]
    # second run the same day does not search again
    monkeypatch.setattr(websearch, "_search", lambda *a, **k: (_ for _ in ()).throw(AssertionError))
    run_web(cfg, store, Classifier(cfg), stats)
