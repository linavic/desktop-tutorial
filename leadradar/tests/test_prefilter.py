import json
from pathlib import Path

import yaml

from leadradar import prefilter
from leadradar.classifier import Classifier

HERE = Path(__file__).resolve().parent.parent
CFG = yaml.safe_load((HERE / "config.example.yaml").read_text(encoding="utf-8"))
MSGS = {m["msg_id"]: m for m in json.loads((HERE / "demo_messages.json").read_text(encoding="utf-8"))}

EXPECTED_LEADS = {101, 201, 203, 103, 204, 106}


def test_language():
    assert prefilter.detect_language("ищу косметолога") == "ru"
    assert prefilter.detect_language("מחפשת קוסמטיקאית") == "he"


def test_demo_leads_keyword_mode(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_AUTH_TOKEN", raising=False)
    clf = Classifier(CFG)
    found = set()
    for mid, m in MSGS.items():
        pre = prefilter.check(m["text"], CFG)
        if pre.passed and clf.classify(m["text"], m["group_title"], pre)["is_lead"]:
            found.add(mid)
    assert found == EXPECTED_LEADS


def test_lips_russian_service_detected():
    pre = prefilter.check(MSGS[201]["text"], CFG)
    assert "עיצוב שפתיים" in pre.services
