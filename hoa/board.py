"""The Board of Directors.

All of them are volunteers. Every one of them will remind you of this.
"""

from __future__ import annotations

import hashlib
import random
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Callable

YEA, NAY, ABSTAIN, ABSENT = "Yea", "Nay", "Abstain", "Absent"

FAVORED = ("beige", "greige", "property value", "uniform", "consistent",
           "compliance", "fine", "committee", "rule")
MONEY = ("budget", "cost", "dues", "assessment", "reserve", "money", "$")


@dataclass
class Member:
    name: str
    title: str
    bio: str
    vote: Callable[[str, random.Random, dict], str]


def _president(text, rng, votes):
    t = text.lower()
    if any(w in t for w in FAVORED):
        return YEA
    return NAY


def _vice_president(text, rng, votes):
    # Has never voted differently from the President. Not once.
    return votes.get("president", ABSTAIN)


def _treasurer(text, rng, votes):
    if not any(w in text.lower() for w in MONEY):
        return ABSENT
    return NAY  # The reserve fund is "fine." Do not ask about it.


def _secretary(text, rng, votes):
    return ABSTAIN  # Too busy taking minutes.


def _member_at_large(text, rng, votes):
    # Decides on whether it affects the view from their kitchen window.
    if rng.random() < 0.35:
        return ABSENT
    return YEA if rng.random() < 0.4 else NAY


BOARD: dict[str, Member] = {
    "president": Member(
        "Karen Whitcombe-Pruitt", "President",
        "President since the neighborhood was built. Ran unopposed seven "
        "times. Carries a tape measure. Has asked to speak to the "
        "manager, and was told she is the manager.", _president),
    "vice_president": Member(
        "Gary Pruitt", "Vice President",
        "No relation (to anyone who is asking).", _vice_president),
    "treasurer": Member(
        "Mr. Hendricks", "Treasurer",
        "Last seen at a meeting in 2019. Still signs every check.",
        _treasurer),
    "secretary": Member(
        "Bev", "Secretary",
        "Writes the minutes. The minutes are always 'pending approval.'",
        _secretary),
    "member_at_large": Member(
        "Chad Okonkwo-Lindqvist", "Member-at-Large",
        "Joined to fight a fine. Stayed for the power.",
        _member_at_large),
}

QUORUM = 3

PROCEEDINGS = [
    "Meeting called to order at 7:04 PM. The clubhouse is closed for "
    "renovation, so the meeting is in the President's garage.",
    "Forty minutes were spent on one resident's garbage can.",
    "The Pledge of Allegiance was recited. The Board reminded everyone "
    "that flags are welcome, subject to Article VIII.",
    "A homeowner tried to speak during Open Forum. Open Forum was moved "
    "to the end of the agenda, after adjournment.",
    "The landscaping contract was renewed with the President's "
    "nephew's company, again.",
    "Someone asked about the reserve study. The question was tabled.",
    "The Board ran out of time for new business, which it does every "
    "month.",
    "A motion to stop sending violation notices by certified mail "
    "failed. Certified mail is how people know it matters.",
]


@dataclass
class Ruling:
    petition: str
    votes: dict[str, str]
    outcome: str
    reason: str
    proceedings: list[str]
    when: datetime
    review_deadline: datetime

    def minutes(self) -> str:
        lines = [
            f"## Regular Meeting of the Board, "
            f"{self.when.strftime('%B %d, %Y')}",
            "",
            f"**Architectural Change Request:** {self.petition}",
            "",
            "**Proceedings:**",
        ]
        lines += [f"- {p}" for p in self.proceedings]
        lines += ["", "**Roll call vote:**"]
        for key, v in self.votes.items():
            m = BOARD[key]
            lines.append(f"- {m.title} {m.name}: {v}")
        lines += [
            "",
            f"**Outcome:** {self.outcome}. {self.reason}",
            "",
            "_Minutes recorded by Bev. Approval pending._",
            "",
        ]
        return "\n".join(lines)


def convene(petition: str, now: datetime | None = None) -> Ruling:
    """Hold a meeting. Same petition on the same day gets the same
    result. The Board is nothing if not consistent."""
    now = now or datetime.now()
    seed = hashlib.sha256(
        f"{petition}|{now.date().isoformat()}".encode()).hexdigest()
    rng = random.Random(seed)

    votes: dict[str, str] = {}
    for key, member in BOARD.items():
        votes[key] = member.vote(petition, rng, votes)

    present = [v for v in votes.values() if v != ABSENT]
    yeas = sum(1 for v in present if v == YEA)
    nays = sum(1 for v in present if v == NAY)
    proceedings = rng.sample(PROCEEDINGS, k=3)
    deadline = now + timedelta(days=45)

    if len(present) < QUORUM:
        outcome = "TABLED"
        reason = ("Quorum was not reached. The request goes on next "
                  "month's agenda, where it will also not be reached.")
    elif yeas > nays:
        outcome = "APPROVED, WITH CONDITIONS"
        reason = ("Approved on the condition that the change be painted "
                  "Greige No. 1, and that a new application be filed if "
                  "anything about it changes, including its purpose.")
    elif yeas == nays:
        outcome = "REFERRED TO COMMITTEE"
        reason = ("Referred to the Architectural Review Committee. It "
                  "meets quarterly. Its members are the Board.")
    else:
        outcome = "DENIED"
        reason = ("The Board does not have to give a reason. As a "
                  "courtesy, here is one: it could affect property "
                  "values.")
    return Ruling(petition, votes, outcome, reason, proceedings, now,
                  deadline)


def hear_appeal(entry: dict) -> str:
    """Appeals are heard by the people who issued the fine.
    See citations 'little_free_library' and 'mooresville_paint'."""
    return (
        f"Appeal of {entry['id']} (Article {entry['article']}) was heard "
        f"in executive session. The homeowner was given three minutes. "
        f"The Board then went into a closed session lasting four minutes. "
        f"Decision: UPHELD. A hearing fee has been assessed."
    )
