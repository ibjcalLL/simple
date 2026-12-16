"""Android entry point for Universal AstroSuite."""
from __future__ import annotations

import traceback
from app import AstroSuiteApp


def main() -> None:
    try:
        AstroSuiteApp().run()
    except Exception:
        traceback.print_exc()
        raise


if __name__ == "__main__":
    main()
