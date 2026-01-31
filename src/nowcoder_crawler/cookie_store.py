import json
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Optional


@dataclass(frozen=True)
class CookieBundle:
    saved_at: datetime
    expires_at: datetime
    cookies: list[dict[str, Any]]


def default_cookie_file() -> Path:
    return Path.cwd() / "cookies" / "nowcoder_cookies.json"


def load_cookie_bundle(cookie_file: Path) -> Optional[CookieBundle]:
    if not cookie_file.exists():
        return None

    data = json.loads(cookie_file.read_text(encoding="utf-8"))
    saved_at = datetime.fromisoformat(data["saved_at"])
    expires_at = datetime.fromisoformat(data["expires_at"])
    cookies = data.get("cookies", [])
    return CookieBundle(saved_at=saved_at, expires_at=expires_at, cookies=cookies)


def save_cookie_bundle(cookie_file: Path, cookies: list[dict[str, Any]], ttl_days: int = 7) -> None:
    cookie_file.parent.mkdir(parents=True, exist_ok=True)
    now = datetime.now()
    payload = {
        "saved_at": now.isoformat(),
        "expires_at": (now + timedelta(days=ttl_days)).isoformat(),
        "cookies": cookies,
    }
    cookie_file.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

