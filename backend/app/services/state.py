from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class RuntimeState:
    history: dict[str, list[dict[str, Any]]] = field(default_factory=dict)
    feedback: list[dict[str, str]] = field(default_factory=list)
    stats: dict[str, Any] = field(
        default_factory=lambda: {
            "pages_indexed": 0,
            "last_crawl": None,
            "pages_updated": 0,
            "pages_added": 0,
            "pages_deleted": 0,
            "total_questions": 0,
            "logs": [],
        }
    )

    def record_sync(self, result: dict[str, Any]) -> None:
        self.stats.update(
            {
                "pages_indexed": result["total"],
                "last_crawl": result["last_crawl"],
                "pages_updated": len(result["updated"]),
                "pages_added": len(result["added"]),
                "pages_deleted": len(result["deleted"]),
            }
        )
        self.stats["logs"].append(
            "Sync completed: "
            f"{result['total']} pages, {len(result['added'])} added, "
            f"{len(result['updated'])} updated, {len(result['deleted'])} deleted"
        )
