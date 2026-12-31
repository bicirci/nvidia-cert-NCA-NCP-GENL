"""[RETIRED 2026-12-31] Legacy Gmail [NCP-CMD] poller.

The Gmail `[NCP-CMD]` command channel and `processed_cmd_ids` were formally
retired in favor of Linear MCP (`GEM` / `NCP-GENL Sync` / label `ncp-cmd`).
This file is kept only as an explicit tombstone for historical auditability.
"""

from __future__ import annotations

import sys


def main() -> None:
    raise SystemExit(
        "RETIRED (2026-12-31): Gmail [NCP-CMD] polling is disabled. "
        "Use Linear MCP (team GEM / project NCP-GENL Sync / label ncp-cmd / state Todo)."
    )


if __name__ == "__main__":
    main()
