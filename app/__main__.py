"""Entry point for `python -m app`."""

import sys

from app.cli import main

if __name__ == "__main__":
    # Saved output may use an encoding without every character in job titles
    sys.stdout.reconfigure(errors="replace")
    sys.stderr.reconfigure(errors="replace")
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
