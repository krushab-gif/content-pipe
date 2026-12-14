from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Credentials:
    """Test-account login. Held in memory for one run only.

    repr is disabled so an accidental log line or traceback cannot print them.
    """

    username: str = field(repr=False)
    password: str = field(repr=False)
