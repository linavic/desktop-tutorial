"""Read-only Telegram scanner (Telethon, your own user account).

It only READS public groups/channels you list. It never joins, posts, reacts or sends DMs.
"""
from __future__ import annotations

import asyncio
import os
from datetime import datetime, timedelta, timezone
from typing import AsyncIterator

SESSION = os.path.join(os.path.dirname(__file__), "..", "data", "leadradar")


def _client():
    from telethon import TelegramClient

    api_id, api_hash = os.getenv("TG_API_ID"), os.getenv("TG_API_HASH")
    if not api_id or not api_hash:
        raise SystemExit("חסרים TG_API_ID / TG_API_HASH בקובץ .env (ראו README)")
    os.makedirs(os.path.dirname(SESSION), exist_ok=True)
    return TelegramClient(SESSION, int(api_id), api_hash)


def _chat_key(group: str) -> str:
    g = group.strip()
    for p in ("https://", "http://", "t.me/", "@"):
        g = g.replace(p, "")
    return g.strip("/")


async def login() -> None:
    client = _client()
    await client.start()  # asks for phone + code once, then keeps a session file
    me = await client.get_me()
    print(f"מחוברת כ: {me.first_name} (@{me.username or '-'})")
    await client.disconnect()


async def find_groups(query: str, limit: int = 30) -> None:
    """Search Telegram's public directory for groups/channels by a word."""
    from telethon.tl.functions.contacts import SearchRequest

    client = _client()
    await client.start()
    res = await client(SearchRequest(q=query, limit=limit))
    for ch in res.chats:
        kind = "ערוץ" if getattr(ch, "broadcast", False) else "קבוצה"
        members = getattr(ch, "participants_count", None) or "?"
        uname = getattr(ch, "username", None)
        if uname:
            print(f"{kind:5} | {members:>7} | t.me/{uname} | {ch.title}")
    await client.disconnect()


def _author(sender) -> dict:
    """Returns author info, or {} if the post isn't from a real person."""
    from telethon.tl.types import User

    if not isinstance(sender, User) or sender.bot:
        return {}
    username = sender.username or next((u.username for u in (sender.usernames or []) if u.active), None)
    name = " ".join(x for x in (sender.first_name, sender.last_name) if x)
    return {
        "author_id": sender.id,
        "author_name": name,
        "author_username": username or "",
        "dm_link": f"https://t.me/{username}" if username else "",
    }


async def iter_new_messages(groups: list[str], store, hours_back: int, max_per_group: int) -> AsyncIterator[dict]:
    client = _client()
    await client.start()
    since = datetime.now(timezone.utc) - timedelta(hours=hours_back)
    try:
        for group in groups:
            key = _chat_key(group)
            try:
                entity = await client.get_entity(key)
            except Exception as e:  # noqa: BLE001
                print(f"  ! לא הצלחתי לפתוח את {group}: {e}")
                continue
            title = getattr(entity, "title", key)
            username = getattr(entity, "username", None)
            last = store.last_id(key)
            newest = last
            count = 0
            # Oldest-first from the cursor, so a capped batch never skips unread messages:
            # whatever is left over is picked up by the next scan.
            kwargs = {"min_id": last} if last else {"offset_date": since}
            async for m in client.iter_messages(entity, limit=max_per_group, reverse=True, **kwargs):
                newest = max(newest, m.id)
                text = m.message or ""
                if not text.strip():
                    continue
                author = _author(await m.get_sender())
                if not author:
                    continue  # channel posts, bots, anonymous admins
                count += 1
                link = (f"https://t.me/{username}/{m.id}" if username
                        else f"https://t.me/c/{entity.id}/{m.id}")
                yield {
                    "chat": key, "msg_id": m.id, "group_title": title,
                    "date": m.date.astimezone().isoformat(timespec="minutes"),
                    "text": text, "message_link": link, **author,
                }
            store.set_last_id(key, newest)
            print(f"  · {title}: {count} הודעות חדשות")
            await asyncio.sleep(2)  # be gentle with Telegram
    finally:
        await client.disconnect()
