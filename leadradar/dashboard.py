"""Builds a single self-contained RTL HTML page with the found leads."""
from __future__ import annotations

import html
import json
from datetime import datetime
from pathlib import Path

PAGE = """<!DOCTYPE html>
<html lang="he" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>LeadRadar – לידים</title>
<style>
:root{--bg:#faf7f5;--card:#fff;--ink:#2b2b2b;--muted:#7a7470;--accent:#b5677d;--line:#ece6e2}
*{box-sizing:border-box}body{margin:0;font-family:system-ui,-apple-system,"Segoe UI",Arial,sans-serif;background:var(--bg);color:var(--ink)}
header{padding:20px 16px 8px;max-width:860px;margin:auto}h1{margin:0;font-size:22px}
.sub{color:var(--muted);font-size:13px;margin-top:4px}
.bar{display:flex;gap:8px;flex-wrap:wrap;max-width:860px;margin:10px auto;padding:0 16px}
.bar select,.bar input{padding:7px 9px;border:1px solid var(--line);border-radius:8px;background:#fff;font:inherit}
main{max-width:860px;margin:auto;padding:0 16px 40px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px;margin:12px 0}
.card.done{opacity:.45}
.meta{display:flex;gap:8px;flex-wrap:wrap;font-size:12px;color:var(--muted);align-items:center}
.tag{background:#f4e9ed;color:var(--accent);border-radius:999px;padding:2px 9px;font-size:12px}
.tag.hi{background:var(--accent);color:#fff}
.summary{font-weight:600;margin:8px 0 4px}
.text{white-space:pre-wrap;background:#fbfaf9;border-right:3px solid var(--line);padding:8px 10px;margin:6px 0;font-size:14px}
.text[dir=ltr]{border-right:0;border-left:3px solid var(--line)}
.why{font-size:12px;color:var(--muted)}
textarea{width:100%;min-height:96px;border:1px solid var(--line);border-radius:8px;padding:8px;font:inherit;font-size:14px}
.actions{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}
.btn{border:1px solid var(--accent);color:var(--accent);background:#fff;border-radius:8px;padding:6px 12px;font:inherit;font-size:13px;cursor:pointer;text-decoration:none}
.btn.primary{background:var(--accent);color:#fff}
.empty{color:var(--muted);text-align:center;padding:40px}
.note{font-size:12px;color:var(--muted);max-width:860px;margin:0 auto;padding:0 16px}
</style></head><body>
<header><h1>LeadRadar · לידים לאסתטיקה</h1>
<div class="sub">עודכן: __UPDATED__ · __COUNT__ · מצב: __MODE__</div></header>
<div class="bar">
<select id="fs"><option value="">כל הטיפולים</option>__SERVICE_OPTIONS__</select>
<select id="fl"><option value="">כל השפות</option><option value="he">עברית</option><option value="ru">רוסית</option></select>
<select id="fsrc"><option value="">כל המקורות</option><option value="tg">טלגרם</option><option value="web">אינטרנט</option></select>
<select id="fk"><option value="lead">רק לידים</option><option value="all">גם מה שנפסל</option></select>
<select id="fst"><option value="open">פתוחים</option><option value="">הכול</option><option value="done">טופלו</option></select>
<input id="fq" placeholder="חיפוש חופשי">
</div>
<p class="note">ההודעות נשלחות ידנית בלבד, אחת-אחת, ורק למי שביקש/ה בעצמו/ה המלצה. ערכי את הטיוטה לפני שליחה.</p>
<main id="list"></main>
<script>
const LEADS = __DATA__;
const st = JSON.parse(localStorage.getItem("leadradar_status")||"{}");
const esc = s => (s||"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
function render(){
  const fs=document.getElementById("fs").value, fl=document.getElementById("fl").value,
        fst=document.getElementById("fst").value, fq=document.getElementById("fq").value.toLowerCase();
  const out=[];
  for(const l of LEADS){
    const key=l.chat+"/"+l.msg_id, done=!!st[key], r=l.result||{}, rej=!r.is_lead;
    if(rej && document.getElementById("fk").value!=="all") continue;
    if(fs && !(r.services||[]).includes(fs)) continue;
    if(fl && l.language!==fl) continue;
    const isWeb=(l.chat||"").startsWith("web:"), fsrc=document.getElementById("fsrc").value;
    if(fsrc==="web" && !isWeb) continue; if(fsrc==="tg" && isWeb) continue;
    if(fst==="open" && done) continue; if(fst==="done" && !done) continue;
    if(fq && !(l.text+" "+(r.summary_he||"")+" "+l.group_title).toLowerCase().includes(fq)) continue;
    const dir=l.language==="ru"?"ltr":"rtl";
    const tags=(r.services||[]).map(s=>`<span class="tag">${esc(s)}</span>`).join("");
    const urg=r.urgency==="high"?'<span class="tag hi">דחוף</span>':"";
    const who=l.author_username?"@"+esc(l.author_username):esc(l.author_name||"ללא שם משתמש");
    const dm=l.dm_link?`<a class="btn primary" target="_blank" href="${esc(l.dm_link)}">לפתוח צ'אט עם ${who}</a>`
                     :`<span class="why">${(l.chat||"").startsWith("web:")?"פונים דרך האתר עצמו (קישור למקור)":"אין שם משתמש ציבורי: אפשר להגיב בקבוצה (קישור להודעה)"}</span>`;
    out.push(`<div class="card ${done||rej?"done":""}" data-k="${esc(key)}">${rej?'<div class="why">נפסל: '+esc(r.reason||"")+'</div>':""}
      <div class="meta">${urg}${tags}<span>${esc(l.group_title)}</span><span>${esc((l.date||"").replace("T"," ").slice(0,16))}</span>
      <span>${who}</span>${r.location?`<span>📍 ${esc(r.location)}</span>`:""}<span>ביטחון ${Math.round((r.confidence||0)*100)}%</span></div>
      ${r.summary_he?`<div class="summary">${esc(r.summary_he)}</div>`:""}
      <div class="text" dir="${dir}">${esc(l.text)}</div>
      <div class="why">${esc(r.reason||"")}</div>
      <div style="margin-top:8px;font-size:13px">טיוטת הודעה ראשונה:</div>
      <textarea dir="${dir}">${esc(r.draft||"")}</textarea>
      <div class="actions">
        <button class="btn" onclick="cp(this)">העתקת הטיוטה</button>${dm}
        ${l.message_link?`<a class="btn" target="_blank" href="${esc(l.message_link)}">${(l.chat||"").startsWith("web:")?"לפתוח את המקור":"להודעה בקבוצה"}</a>`:""}
        <button class="btn" onclick="tg(this)">${done?"החזרה לפתוחים":"סימון כטופל"}</button>
      </div></div>`);
  }
  document.getElementById("list").innerHTML = out.join("") || '<div class="empty">אין לידים להצגה</div>';
}
function cp(b){const t=b.closest(".card").querySelector("textarea");navigator.clipboard.writeText(t.value);b.textContent="הועתק ✓";}
function tg(b){const k=b.closest(".card").dataset.k; if(st[k]) delete st[k]; else st[k]=Date.now();
  localStorage.setItem("leadradar_status",JSON.stringify(st)); render();}
for(const id of ["fk","fs","fl","fst","fsrc"]) document.getElementById(id).onchange=render;
document.getElementById("fq").oninput=render;
render();
</script></body></html>"""


def build(leads: list[dict], out_path: str | Path, mode: str, stats: dict | None = None) -> Path:
    n_leads = sum(1 for l in leads if l.get("result", {}).get("is_lead"))
    services = sorted({s for l in leads for s in (l.get("result", {}).get("services") or [])})
    options = "".join(f'<option value="{html.escape(s)}">{html.escape(s)}</option>' for s in services)
    data = json.dumps(leads, ensure_ascii=False).replace("</", "<\\/")
    page = (PAGE.replace("__DATA__", data)
            .replace("__SERVICE_OPTIONS__", options)
            .replace("__COUNT__", f"{n_leads} לידים" + (
                f" · בסריקה האחרונה נקראו {stats['seen']} הודעות חדשות"
                f" ({stats.get('old', 0)} כבר נבדקו קודם), {stats['candidates']} התאימו למילות המפתח"
                if stats else ""))
            .replace("__MODE__", mode.replace("ai (", "AI (") if mode.startswith("ai") else "מילות מפתח בלבד")
            .replace("__UPDATED__", datetime.now().strftime("%d.%m.%Y %H:%M")))
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    return out
