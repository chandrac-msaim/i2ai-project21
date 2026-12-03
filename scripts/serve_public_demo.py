"""Serve the built portal on loopback for an explicitly requested temporary tunnel.

    python scripts/serve_public_demo.py --settings .env.public-demo --port 8012

The settings file is local and ignored. Never seed or reset a database here.
"""
import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--settings", type=Path, default=ROOT / ".env.public-demo")
    parser.add_argument("--port", type=int, default=8012)
    args = parser.parse_args()
    settings = args.settings if args.settings.is_absolute() else ROOT / args.settings
    if not settings.is_file():
        parser.error("Create the ignored .env.public-demo file first; see docs/submission/PUBLIC_DEMO.md")
    for line in settings.read_text().splitlines():
        if line.strip() and not line.lstrip().startswith("#"):
            key, value = line.split("=", 1)
            os.environ[key.strip()] = value.strip()
    sys.path.insert(0, str(ROOT / "backend"))
    import uvicorn

    uvicorn.run("app.public_demo:create_public_demo", factory=True, host="127.0.0.1", port=args.port)


if __name__ == "__main__":
    main()
