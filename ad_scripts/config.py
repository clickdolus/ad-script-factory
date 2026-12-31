"""Central config: loads .env and exposes the DeepSeek API key."""

import os
from pathlib import Path

from dotenv import load_dotenv

# Walk up from this file until we find a .env, then load it.
_here = Path(__file__).resolve().parent
for _candidate in [_here, _here.parent, _here.parent.parent]:
    _env_file = _candidate / ".env"
    if _env_file.exists():
        load_dotenv(_env_file, override=False)
        break

DEEPSEEK_API_KEY: str = os.getenv("DEEPSEEK_API_KEY", "")
