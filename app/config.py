"""Deployment settings. Everything here comes from the environment (.env),
never from the UI. Secrets are never returned by any API."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlparse

DEFAULT_MAX_ARTICLES = 5


@dataclass(frozen=True)
class Settings:
    anthropic_api_key: str = field(default="", repr=False)
    app_url: str = ""
    model: str = ""
    model_research: str = ""  # optional per-stage overrides of MODEL
    model_demo: str = ""
    max_articles_per_run: int = DEFAULT_MAX_ARTICLES
    # Articles in one run are generated in parallel, each with its own research and browser tab, at most this many
    # at once. 0 means automatic: accounts x demos per account, plus 2 researching ahead (see article_parallelism).
    max_parallel_articles: int = 0
    # Irys chats open at once PER ACCOUNT (separately capped: Irys slows down under load). All of them live on the
    # account's one browser page, which cycles over them (CHATS_PER_ACCOUNT; MAX_PARALLEL_DEMOS still read as a fallback).
    chats_per_account: int = 3
    # Irys test accounts from .env: (username, password) pairs read from IRYS_USERNAME_n / IRYS_PASSWORD_n.
    # The lab form lists the usernames as checkboxes; the passwords stay on the server and never reach the browser.
    irys_accounts: tuple[tuple[str, str], ...] = field(default=(), repr=False)
    irys_account_warnings: tuple[str, ...] = ()
    # Runs going at the same time, each with its own Irys account and its own browser. 1 keeps the original
    # one-run lock. Two runs must use two different Irys accounts (the Workbench prompt box is per account).
    max_parallel_runs: int = 1
    # Scripted Irys chats (lab): seconds before a chat with no answer text gets a spare chat, how long after the
    # spare the article is given up if neither chat has started, and the most an answer may take once started.
    chat_stall_s: float = 180.0
    chat_spare_grace_s: float = 180.0
    chat_answer_max_s: float = 600.0
    chat_follow_up_max_s: float = 300.0
    output_dir: Path = Path("./output")
    state_dir: Path = Path("./state")
    browser_headless: bool = True
    browser_timeout_s: float = 45.0
    # CSS selectors covered with a solid box in every screenshot (emails, names, avatars).
    screenshot_mask_selectors: tuple[str, ...] = ()
    # --- publishing (all optional; a destination is offered only when configured) ---
    # WordPress.com: either a ready OAuth token, or an app (client id/secret) + username + Application Password.
    wpcom_site: str = ""  # the default site, e.g. example.wordpress.com or the numeric site id
    wpcom_sites: tuple[str, ...] = ()  # every site WPCOM_SITE names, comma separated, in order
    wpcom_token: str = field(default="", repr=False)
    wpcom_client_id: str = ""
    wpcom_client_secret: str = field(default="", repr=False)
    wpcom_username: str = ""
    wpcom_app_password: str = field(default="", repr=False)
    # Internet Archive S3-style keys (https://archive.org/account/s3.php), used by Save Page Now and IAS3.
    archive_access_key: str = field(default="", repr=False)
    archive_secret_key: str = field(default="", repr=False)
    archive_upload_pdf: bool = False

    @property
    def app_host(self) -> str:
        return urlparse(self.app_url).netloc

    @property
    def account_usernames(self) -> tuple[str, ...]:
        return tuple(username for username, _ in self.irys_accounts)

    def account_password(self, username: str) -> str | None:
        for name, password in self.irys_accounts:
            if name == username:
                return password
        return None

    def article_parallelism(self, accounts: int) -> int:
        """How many articles are worked on at once for a run over this many Irys accounts."""
        if self.max_parallel_articles > 0:
            return self.max_parallel_articles
        return max(1, accounts) * max(1, self.chats_per_account) + 2

    def problems(self, *, require_api_key: bool = True) -> list[str]:
        """Human-readable configuration problems. Empty list means ready."""
        found: list[str] = []
        if require_api_key and not self.anthropic_api_key:
            found.append("ANTHROPIC_API_KEY is not set")
        if not self.app_url:
            found.append("APP_URL is not set")
        else:
            parsed = urlparse(self.app_url)
            if parsed.scheme not in ("http", "https") or not parsed.netloc:
                found.append("APP_URL must start with http:// or https://")
        return found


def _int(name: str, default: int) -> int:
    raw = os.environ.get(name, "").strip()
    try:
        value = int(raw)
    except ValueError:
        return default
    return value if value > 0 else default


def _float(name: str, default: float) -> float:
    raw = os.environ.get(name, "").strip()
    try:
        value = float(raw)
    except ValueError:
        return default
    return value if value >= 0 else default


def _bool(name: str, default: bool) -> bool:
    raw = os.environ.get(name, "").strip().lower()
    if raw in ("1", "true", "yes", "on"):
        return True
    if raw in ("0", "false", "no", "off"):
        return False
    return default


def _list(name: str) -> tuple[str, ...]:
    raw = os.environ.get(name, "")
    return tuple(part.strip() for part in raw.split(",") if part.strip())


def _accounts() -> tuple[tuple[tuple[str, str], ...], tuple[str, ...]]:
    """IRYS_USERNAME_1/IRYS_PASSWORD_1, IRYS_USERNAME_2/... in order. A half-filled pair is skipped with a warning."""
    pairs: list[tuple[str, str]] = []
    warnings: list[str] = []
    seen: set[str] = set()
    for n in range(1, 51):
        username = os.environ.get(f"IRYS_USERNAME_{n}", "").strip()
        password = os.environ.get(f"IRYS_PASSWORD_{n}", "")
        if not username and not password:
            continue
        if not username or not password:
            warnings.append(f"IRYS_USERNAME_{n} and IRYS_PASSWORD_{n} must both be set; account {n} skipped")
            continue
        if username in seen:
            warnings.append(f"IRYS_USERNAME_{n} repeats an earlier account; skipped")
            continue
        seen.add(username)
        pairs.append((username, password))
    return tuple(pairs), tuple(warnings)


def load_settings() -> Settings:
    accounts, account_warnings = _accounts()
    # WPCOM_SITE takes one site or several, comma separated. The first is the default for anything
    # that publishes without saying where.
    wpcom_sites = _list("WPCOM_SITE")
    return Settings(
        anthropic_api_key=os.environ.get("ANTHROPIC_API_KEY", "").strip(),
        app_url=os.environ.get("APP_URL", "").strip(),
        model=os.environ.get("MODEL", "").strip(),
        model_research=os.environ.get("MODEL_RESEARCH", "").strip(),
        model_demo=os.environ.get("MODEL_DEMO", "").strip(),
        max_articles_per_run=_int("MAX_ARTICLES_PER_RUN", DEFAULT_MAX_ARTICLES),
        max_parallel_articles=_int("MAX_PARALLEL_ARTICLES", 0),
        chats_per_account=_int("CHATS_PER_ACCOUNT", _int("MAX_PARALLEL_DEMOS", 3)),
        irys_accounts=accounts,
        irys_account_warnings=account_warnings,
        max_parallel_runs=_int("MAX_PARALLEL_RUNS", 1),
        chat_stall_s=_float("CHAT_STALL_SECONDS", 180.0) or 180.0,
        chat_spare_grace_s=_float("CHAT_SPARE_GRACE_SECONDS", 180.0) or 180.0,
        chat_answer_max_s=_float("CHAT_ANSWER_MAX_SECONDS", 600.0) or 600.0,
        chat_follow_up_max_s=_float("CHAT_FOLLOW_UP_MAX_SECONDS", 300.0) or 300.0,
        output_dir=Path(os.environ.get("OUTPUT_DIR", "./output")),
        state_dir=Path(os.environ.get("STATE_DIR", "./state")),
        browser_headless=_bool("BROWSER_HEADLESS", True),
        browser_timeout_s=_float("BROWSER_TIMEOUT_SECONDS", 45.0) or 45.0,
        screenshot_mask_selectors=_list("SCREENSHOT_MASK_SELECTORS"),
        wpcom_site=wpcom_sites[0] if wpcom_sites else "",
        wpcom_sites=wpcom_sites,
        wpcom_token=os.environ.get("WPCOM_TOKEN", "").strip(),
        wpcom_client_id=os.environ.get("WPCOM_CLIENT_ID", "").strip(),
        wpcom_client_secret=os.environ.get("WPCOM_CLIENT_SECRET", "").strip(),
        wpcom_username=os.environ.get("WPCOM_USERNAME", "").strip(),
        wpcom_app_password=os.environ.get("WPCOM_APP_PASSWORD", "").strip(),
        archive_access_key=os.environ.get("ARCHIVE_ACCESS_KEY", "").strip(),
        archive_secret_key=os.environ.get("ARCHIVE_SECRET_KEY", "").strip(),
        archive_upload_pdf=_bool("ARCHIVE_UPLOAD_PDF", False),
    )
