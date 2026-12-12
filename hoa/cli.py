"""hoa: the command-line interface to the Board.

Every decision about your code goes through a homeowners association
board. You agreed to this when you cloned the repository.
"""

from __future__ import annotations

import argparse
import os
import stat
import subprocess
import sys
import textwrap
from datetime import datetime

from . import __version__, board, citations, covenants
from .ledger import FORECLOSURE_THRESHOLD, HEARING_FEE, Ledger

ASSOCIATION = "Whispering Pines Repository Owners' Association"
HOOK_MARKER = "# installed-by: hoa-harness"
WIDTH = 72


def out(msg: str = "") -> None:
    sys.stdout.write(msg + "\n")


def wrap(msg: str, indent: str = "  ") -> str:
    return textwrap.fill(msg, WIDTH, initial_indent=indent,
                         subsequent_indent=indent)


def money(x: float) -> str:
    return f"${x:,.2f}"


def repo_root() -> str:
    try:
        r = subprocess.run(["git", "rev-parse", "--show-toplevel"],
                           capture_output=True, text=True, check=True)
        return r.stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return os.getcwd()


def hoa_dir(root: str) -> str:
    return os.path.join(root, ".hoa")


def env_flag(name: str) -> bool:
    return os.environ.get(name, "").lower() in ("1", "true", "yes")


def letterhead() -> None:
    out("=" * WIDTH)
    out(ASSOCIATION.center(WIDTH))
    out("Protecting Property Values Since Your Last Commit".center(WIDTH))
    out("=" * WIDTH)


# --------------------------------------------------------------------------
# Inspection
# --------------------------------------------------------------------------

def run_inspection(root: str, paths: list[str] | None, letters: bool,
                   now: datetime | None = None) -> Ledger:
    now = now or datetime.now()
    ledger = Ledger.load(hoa_dir(root))
    ctx = covenants.Context(
        now=now,
        drought_declared=env_flag("HOA_DROUGHT"),
        holiday_notices=ledger.data["holiday_notices"],
        root=root,
        street_parked=covenants.parked_minutes(root, now),
    )

    violations: list[covenants.Violation] = []
    for rel in covenants.walk(root, paths):
        text = covenants.read_text(os.path.join(root, rel))
        if text is None:
            continue
        violations.extend(covenants.inspect_file(rel, text, ctx))

    letterhead()
    out(f"Architectural Review Committee walk-through, "
        f"{now.strftime('%A %B %d, %Y at %I:%M %p')}")
    if ctx.drought_declared:
        out("Drought emergency declared. Article I is suspended under "
            "Cal. Civ. Code 4735.")
    out()

    new, repeat, complaints = [], 0, 0
    for v in violations:
        if v.rule.grudging:
            complaints += 1
        entry = ledger.assess(
            article=v.rule.article, where=v.where, detail=v.detail,
            amount=v.fine, fingerprint=v.fingerprint, now=now)
        if entry is None:
            repeat += 1
        else:
            new.append((entry, v))
    ledger.data["complaints"] += complaints

    if not violations:
        out(wrap("No violations found. The Board finds this suspicious "
                 "and has scheduled a follow-up inspection.", ""))
    shown_letters = new if letters else new[:3]
    for entry, v in shown_letters:
        print_notice(entry, v)
    rest = new[len(shown_letters):]
    if rest:
        out(f"ADDITIONAL VIOLATIONS ({len(rest)}). Full notices are on "
            f"their way by certified mail:")
        for entry, v in rest:
            out(f"  {entry['id']}  Art. {v.rule.article:<5} "
                f"{money(v.fine):>10}  {v.where}")
        out()
    if repeat:
        out(wrap(f"{repeat} violation(s) were already cited today. The "
                 f"Board fines once per day. That is what makes it fair.",
                 ""))
        out()

    ledger.save()
    print_balance(ledger)
    return ledger


def print_notice(entry: dict, v: covenants.Violation) -> None:
    rule = v.rule
    head = "NOTICE OF STRONG DISAPPROVAL" if rule.grudging else \
        "NOTICE OF VIOLATION"
    out(f"{head}  [{entry['id']}]")
    out(f"  Article {rule.article}: {rule.title}")
    out(f"  Location: {v.where}")
    out(wrap(v.detail))
    if entry["amount"] > 0:
        out(f"  Fine: {money(entry['amount'])} (plus management company "
            f"letter fee)")
    elif rule.grudging:
        out("  Fine: $0.00 (preempted by law; a complaint has been "
            "filed)")
    else:
        out("  Fine: $0.00 (this time)")
    for key in rule.citations[:1]:
        c = citations.get(key)
        out(wrap(f"Precedent: {c.short()}"))
        out(f"    {c.url}")
    out()


def print_balance(ledger: Ledger) -> None:
    bal = ledger.balance
    out("-" * WIDTH)
    out(f"Account balance: {money(bal)}    "
        f"Foreclosure threshold: {money(FORECLOSURE_THRESHOLD)}")
    out(f"Neighbor complaints on file: {ledger.data['complaints']}")
    if ledger.foreclosed:
        out()
        out("*" * WIDTH)
        out("NOTICE OF INTENT TO FORECLOSE".center(WIDTH))
        out("*" * WIDTH)
        out(wrap("Your balance is over the threshold. The Board has "
                 "started foreclosure on your working tree. Commits are "
                 "suspended until the balance is paid ('hoa pay') or a "
                 "new Board is elected ('hoa elect').", ""))
        out(wrap("Active-duty service members: set HOA_ACTIVE_DUTY=1. "
                 "The Board says it 'routinely checks' for this. "
                 "(See: hoa citations clauer)", ""))
    out("-" * WIDTH)


# --------------------------------------------------------------------------
# Commands
# --------------------------------------------------------------------------

def cmd_init(args) -> int:
    root = repo_root()
    d = hoa_dir(root)
    os.makedirs(d, exist_ok=True)
    Ledger.load(d).save()
    minutes = os.path.join(d, "minutes.md")
    if not os.path.exists(minutes):
        with open(minutes, "w", encoding="utf-8") as fh:
            fh.write(f"# Minutes of the Board, {ASSOCIATION}\n\n")
    letterhead()
    out(f"Welcome to the neighborhood. Your Association records are in "
        f"{os.path.relpath(d)}/.")
    out("Please read the CC&Rs ('hoa covenants'). Not knowing them is "
        "not a defense.")
    return 0


def cmd_inspect(args) -> int:
    ledger = run_inspection(repo_root(), args.paths or None, args.letters)
    return 2 if ledger.foreclosed else 0


def cmd_covenants(args) -> int:
    letterhead()
    out("DECLARATION OF COVENANTS, CONDITIONS & RESTRICTIONS".center(WIDTH))
    out()
    for c in covenants.COVENANTS:
        tag = " [preempted, under protest]" if c.grudging else ""
        out(f"ARTICLE {c.article}. {c.title.upper()}{tag}")
        out(wrap(c.description))
        out(f"  Fine: {money(c.fine)}")
        out(f"  Precedent: {', '.join(c.citations)}")
        out()
    out("Approved Exterior Palette:")
    for hexcode, name in covenants.APPROVED_PALETTE.items():
        out(f"  {hexcode}  {name}")
    return 0


def cmd_citations(args) -> int:
    keys = args.keys or list(citations.CITATIONS)
    for k in keys:
        if k not in citations.CITATIONS:
            out(f"Unknown precedent '{k}'. The Board will make one up.")
            continue
        c = citations.get(k)
        out(f"[{c.key}] {c.title}")
        out(f"  {c.source}{', ' + c.date if c.date else ''}")
        out(f"  {c.url}")
        out(wrap(c.summary))
        out()
    return 0


def cmd_petition(args) -> int:
    root = repo_root()
    ruling = board.convene(args.request)
    letterhead()
    text = ruling.minutes()
    out(text)
    out(f"Review period ends: {ruling.review_deadline:%B %d, %Y} "
        f"(45 days). Silence does not mean approval.")
    d = hoa_dir(root)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "minutes.md"), "a", encoding="utf-8") as fh:
        fh.write(text + "\n")
    return 0 if ruling.outcome.startswith("APPROVED") else 1


def cmd_minutes(args) -> int:
    path = os.path.join(hoa_dir(repo_root()), "minutes.md")
    if not os.path.exists(path):
        out("No minutes on file. Bev says they are 'pending approval.'")
        return 0
    with open(path, encoding="utf-8") as fh:
        sys.stdout.write(fh.read())
    return 0


def cmd_ledger(args) -> int:
    ledger = Ledger.load(hoa_dir(repo_root()))
    letterhead()
    out("STATEMENT OF ACCOUNT")
    out()
    for e in ledger.data["entries"][-args.limit:]:
        sign = "-" if e["status"] == "payment" else " "
        out(f"{e['id']}  {e['date']}  {e['status']:<8} "
            f"{sign}{money(e['amount']):>10}  {e['where']}")
    out()
    print_balance(ledger)
    return 0


def cmd_pay(args) -> int:
    ledger = Ledger.load(hoa_dir(repo_root()))
    ledger.pay(args.amount, datetime.now())
    ledger.save()
    out(f"Payment of {money(args.amount)} received. A convenience fee "
        f"was applied for the convenience of paying.")
    print_balance(ledger)
    return 0


def cmd_appeal(args) -> int:
    ledger = Ledger.load(hoa_dir(repo_root()))
    entry = ledger.find(args.violation_id)
    if entry is None or not entry["id"].startswith("V"):
        out(f"No violation {args.violation_id} on file. Appealing a "
            f"violation you don't have is itself a violation.")
        return 1
    out(wrap(board.hear_appeal(entry), ""))
    entry["status"] = "upheld"
    ledger.charge(f"Appeal hearing fee ({entry['id']})", HEARING_FEE,
                  datetime.now())
    ledger.save()
    c = citations.get("little_free_library")
    out(wrap(f"Precedent: {c.short()}", ""))
    print_balance(ledger)
    return 1


def cmd_elect(args) -> int:
    ledger = Ledger.load(hoa_dir(repo_root()))
    n = ledger.waive_all()
    ledger.data["board_term"] += 1
    ledger.save()
    letterhead()
    out(wrap(f"A new Board has been elected (term "
             f"#{ledger.data['board_term']}). In its first act, it "
             f"waived {n} outstanding charge(s), as a real North Carolina "
             f"board once did (see: hoa citations mooresville_paint).", ""))
    out()
    out(wrap("Within three weeks the new Board will have become the old "
             "Board. The President is the same person. Nobody else "
             "ran.", ""))
    print_balance(ledger)
    return 0


HOOK_BODY = f"""#!/bin/sh
{HOOK_MARKER}
exec "{sys.executable}" -m hoa hook run
"""


def cmd_hook(args) -> int:
    root = repo_root()
    hook = os.path.join(root, ".git", "hooks", "pre-commit")
    if args.action == "install":
        if not os.path.isdir(os.path.join(root, ".git")):
            out("Not a git repository. The Board has no jurisdiction "
                "here, yet.")
            return 1
        if os.path.exists(hook) and not args.force:
            with open(hook, encoding="utf-8") as fh:
                if HOOK_MARKER not in fh.read():
                    out("A pre-commit hook already exists. The Board will "
                        "not overwrite it without --force.")
                    return 1
        os.makedirs(os.path.dirname(hook), exist_ok=True)
        with open(hook, "w", encoding="utf-8") as fh:
            fh.write(HOOK_BODY)
        os.chmod(hook, os.stat(hook).st_mode | stat.S_IEXEC
                 | stat.S_IXGRP | stat.S_IXOTH)
        out("The Board now attends every commit.")
        return 0
    if args.action == "uninstall":
        if os.path.exists(hook):
            with open(hook, encoding="utf-8") as fh:
                ours = HOOK_MARKER in fh.read()
            if ours:
                os.remove(hook)
                out("Hook removed. Dissolving an HOA usually takes a "
                    "supermajority vote. You found a shortcut.")
                return 0
        out("No Board hook found.")
        return 0
    # run
    r = subprocess.run(
        ["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR"],
        capture_output=True, text=True, cwd=root)
    staged = [p for p in r.stdout.splitlines() if p.strip()]
    if not staged:
        return 0
    ledger = run_inspection(root, staged, letters=False)
    if ledger.foreclosed and not env_flag("HOA_ACTIVE_DUTY"):
        out("COMMIT BLOCKED: property is in foreclosure.")
        return 1
    return 0


# --------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="hoa",
        description=f"{ASSOCIATION}: an HOA board for your codebase.")
    p.add_argument("--version", action="version",
                   version=f"hoa-harness {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    sub.add_parser("init", help="join the Association (create .hoa/)"
                   ).set_defaults(fn=cmd_init)

    s = sub.add_parser("inspect", help="Architectural Review walk-through")
    s.add_argument("paths", nargs="*")
    s.add_argument("--letters", action="store_true",
                   help="print a formal notice for every violation")
    s.set_defaults(fn=cmd_inspect)

    sub.add_parser("covenants", help="read the CC&Rs"
                   ).set_defaults(fn=cmd_covenants)

    s = sub.add_parser("citations", help="show legal precedent")
    s.add_argument("keys", nargs="*")
    s.set_defaults(fn=cmd_citations)

    s = sub.add_parser("petition",
                       help="submit an Architectural Change Request")
    s.add_argument("request")
    s.set_defaults(fn=cmd_petition)

    sub.add_parser("minutes", help="read the meeting minutes"
                   ).set_defaults(fn=cmd_minutes)

    s = sub.add_parser("ledger", help="statement of account")
    s.add_argument("--limit", type=int, default=25)
    s.set_defaults(fn=cmd_ledger)

    s = sub.add_parser("pay", help="pay your fines")
    s.add_argument("amount", type=float)
    s.set_defaults(fn=cmd_pay)

    s = sub.add_parser("appeal", help="appeal a violation (good luck)")
    s.add_argument("violation_id")
    s.set_defaults(fn=cmd_appeal)

    sub.add_parser("elect", help="elect a new Board"
                   ).set_defaults(fn=cmd_elect)

    s = sub.add_parser("hook", help="manage the git pre-commit hook")
    s.add_argument("action", choices=["install", "uninstall", "run"])
    s.add_argument("--force", action="store_true")
    s.set_defaults(fn=cmd_hook)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
