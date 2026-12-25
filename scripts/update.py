#!/usr/bin/env python3
"""抓取哔哩哔哩开屏品牌插画，下载到 images/ 并更新 data/posters.json。

只依赖 Python 标准库；没有新内容时不改动任何文件，便于 CI 判断是否提交。
"""

from __future__ import annotations

import json
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMAGES_DIR = ROOT / "images"
DATA_FILE = ROOT / "data" / "posters.json"

API_URL = (
    "https://app.bilibili.com/x/v2/splash/brand/list"
    "?appkey=1d8b6e7d45233436&ts=0&sign=78a89e153cd6231a4a4d55013aa063ce"
)
UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
)
ALLOWED_EXT = {"png", "jpg", "jpeg", "webp", "gif"}


def fetch(url: str, timeout: int = 30) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        if resp.status != 200:
            raise RuntimeError(f"请求失败 {resp.status}: {url}")
        return resp.read()


def slugify(name: str) -> str:
    """把标题变成可跨平台使用的文件名片段。"""
    slug = re.sub(r'[\\/:*?"<>|\s]+', "-", name.strip())
    slug = slug.strip(".-")
    return slug or "poster"


def image_ext(url: str) -> str:
    suffix = url.split("?", 1)[0].rsplit(".", 1)[-1].lower()
    return suffix if suffix in ALLOWED_EXT else "webp"


def sort_items(items: dict) -> dict:
    return {k: items[k] for k in sorted(items, key=lambda k: int(k))}


def download_poster(key: str, name: str, hash_: str, url: str, old: dict | None) -> dict:
    """下载一张插画并返回新条目；下载失败时抛出异常，不破坏旧文件。"""
    filename = f"{key}-{slugify(name)}.{image_ext(url)}"
    rel_path = f"images/{filename}"
    target = IMAGES_DIR / filename

    if not (old and old.get("hash") == hash_ and target.exists()):
        content = fetch(url)
        if not content:
            raise RuntimeError(f"下载内容为空: {url}")
        IMAGES_DIR.mkdir(parents=True, exist_ok=True)
        tmp = target.with_suffix(target.suffix + ".tmp")
        tmp.write_bytes(content)
        tmp.replace(target)

    # 名称变化导致文件名变化时，清理旧文件
    if old and old.get("file") and old["file"] != rel_path:
        old_path = ROOT / old["file"]
        if old_path.exists():
            old_path.unlink()

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    entry = {
        "id": int(key),
        "name": name,
        "hash": hash_,
        "file": rel_path,
        "url": url,
        "first_seen": (old or {}).get("first_seen") or today,
    }
    if old and old.get("hash") != hash_:
        entry["updated"] = today
    return entry


def main() -> int:
    data = (
        json.loads(DATA_FILE.read_text(encoding="utf-8"))
        if DATA_FILE.exists()
        else {"updated": "", "items": {}}
    )
    items: dict = data.get("items", {})

    payload = json.loads(fetch(API_URL))
    if payload.get("code") != 0:
        raise RuntimeError(f"接口返回异常: {payload.get('code')} {payload.get('message')}")
    posters = payload.get("data", {}).get("list") or []

    added, updated = [], []

    for poster in posters:
        pid = int(poster["id"])
        key = f"{pid:04d}"
        name = str(poster.get("thumb_name") or f"poster-{key}").strip()
        hash_ = str(poster.get("thumb_hash") or "")
        url = str(poster.get("thumb") or "").replace("http://", "https://")
        if not url:
            continue

        old = items.get(key)
        if old and old.get("hash") == hash_ and (ROOT / old["file"]).exists():
            continue

        try:
            items[key] = download_poster(key, name, hash_, url, old)
        except Exception as exc:  # 单张失败不影响其余图片
            print(f"[跳过] {key} {name}: {exc}", file=sys.stderr)
            continue
        (added if old is None else updated).append(name)

    if added or updated:
        data["items"] = sort_items(items)
        data["updated"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        DATA_FILE.write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print("新增:", "、".join(added) if added else "无")
        print("更新:", "、".join(updated) if updated else "无")
        print("本轮共检查", len(posters), "张开屏图")
    else:
        print("没有新内容（接口共返回", len(posters), "张）")

    return 0


if __name__ == "__main__":
    sys.exit(main())