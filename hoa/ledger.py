"""The Association's books. Audited annually, in theory."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import datetime

# What the Clauers reportedly owed when their HOA foreclosed (see
# citations: "clauer"). The Board adopted it as a round number.
FORECLOSURE_THRESHOLD = 977.55
# Texas Property Code 209.009 bars foreclosing on a lien made up only of
# fines. So every notice comes with a management company letter fee.
LETTER_FEE = 35.00
HEARING_FEE = 75.00
CONVENIENCE_FEE = 4.95


@dataclass
class Ledger:
    path: str
    data: dict

    @classmethod
    def load(cls, hoa_dir: str) -> "Ledger":
        path = os.path.join(hoa_dir, "ledger.json")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
        else:
            data = {}
        data.setdefault("entries", [])
        data.setdefault("holiday_notices", {})
        data.setdefault("complaints", 0)
        data.setdefault("next_id", 1)
        data.setdefault("board_term", 1)
        return cls(path, data)

    def save(self) -> None:
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as fh:
            json.dump(self.data, fh, indent=2, sort_keys=True)
            fh.write("\n")

    # ------------------------------------------------------------------
    @property
    def balance(self) -> float:
        total = 0.0
        for e in self.data["entries"]:
            if e["status"] in ("open", "upheld"):
                total += e["amount"]
            elif e["status"] == "payment":
                total -= e["amount"]
        return round(total, 2)

    @property
    def foreclosed(self) -> bool:
        return self.balance >= FORECLOSURE_THRESHOLD

    def _new_id(self, prefix: str) -> str:
        n = self.data["next_id"]
        self.data["next_id"] = n + 1
        return f"{prefix}-{n:04d}"

    def find(self, entry_id: str) -> dict | None:
        for e in self.data["entries"]:
            if e["id"] == entry_id:
                return e
        return None

    def already_cited_today(self, fingerprint: str, today: str) -> bool:
        return any(
            e.get("fingerprint") == fingerprint and e["date"] == today
            for e in self.data["entries"]
        )

    def assess(self, *, article, where, detail, amount, fingerprint, now):
        """Record a violation. Returns the entry, or None if this exact
        violation was already cited today (fines are per day)."""
        today = now.date().isoformat()
        if self.already_cited_today(fingerprint, today):
            return None
        entry = {
            "id": self._new_id("V"),
            "date": today,
            "article": article,
            "where": where,
            "detail": detail,
            "amount": round(amount, 2),
            "status": "open",
            "fingerprint": fingerprint,
        }
        self.data["entries"].append(entry)
        if amount > 0:
            self.data["entries"].append({
                "id": self._new_id("F"),
                "date": today,
                "article": article,
                "where": where,
                "detail": "Management company letter fee (keeps the lien "
                          "from being 'fines only', per Tex. Prop. Code "
                          "209.009)",
                "amount": LETTER_FEE,
                "status": "open",
            })
        return entry

    def charge(self, detail: str, amount: float, now: datetime) -> dict:
        entry = {
            "id": self._new_id("F"),
            "date": now.date().isoformat(),
            "article": "-",
            "where": "-",
            "detail": detail,
            "amount": round(amount, 2),
            "status": "open",
        }
        self.data["entries"].append(entry)
        return entry

    def pay(self, amount: float, now: datetime) -> dict:
        self.charge("Online payment convenience fee", CONVENIENCE_FEE, now)
        entry = {
            "id": self._new_id("P"),
            "date": now.date().isoformat(),
            "article": "-",
            "where": "-",
            "detail": "Payment received. Thank you for your compliance.",
            "amount": round(amount, 2),
            "status": "payment",
        }
        self.data["entries"].append(entry)
        return entry

    def waive_all(self) -> int:
        n = 0
        for e in self.data["entries"]:
            if e["status"] in ("open", "upheld"):
                e["status"] = "waived"
                n += 1
        self.data["holiday_notices"] = {}
        return n
