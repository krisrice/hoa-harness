"""Declaration of Covenants, Conditions & Restrictions (CC&Rs).

Every rule is enforceable, and some are enforced. Selective enforcement
is a feature with a citation (see Article II).
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import PurePath
from typing import Callable, Iterable

# The Approved Exterior Palette. Hex values are normalized to lowercase.
APPROVED_PALETTE: dict[str, str] = {
    "#d6cfc4": "Greige No. 1",
    "#cfc6b8": "Tasteful Oatmeal",
    "#bfb5a5": "Approved Taupe",
    "#e8e2d6": "Resale Beige",
    "#f4f1ea": "Committee White",
    "#a39e93": "Muted Regret Gray",
    "#5c574f": "Dignified Mulch",
    "#2f2c28": "Wrought Iron (Fence Use Only)",
    "#8b1e1e": "Violation Red (Official Board Use Only)",
}

CODE_EXTS = {
    ".py", ".js", ".ts", ".jsx", ".tsx", ".go", ".rs", ".java", ".c",
    ".h", ".cpp", ".hpp", ".cs", ".rb", ".php", ".sh", ".kt", ".swift",
    ".scala", ".lua", ".sql", ".css", ".scss", ".less", ".vue",
}
COLOR_EXTS = {
    ".css", ".scss", ".sass", ".less", ".html", ".htm", ".svg", ".js",
    ".ts", ".jsx", ".tsx", ".vue", ".json", ".toml", ".yaml", ".yml",
}
# Root-level structures with an approved Architectural Review application.
APPROVED_ROOT_STRUCTURES = {
    "LICENSE", "LICENSE.md", "LICENSE.txt", ".gitignore", ".gitattributes",
    "pyproject.toml", "setup.cfg", "setup.py", "package.json",
    "package-lock.json", "Makefile", "Cargo.toml", "Cargo.lock", "go.mod",
    "go.sum", ".editorconfig", "requirements.txt", "tsconfig.json",
}
LIBRARY_NAMES = ("readme", "contributing", "changelog", "docs")
HOLIDAY_EMOJI = set("\U0001F384\U0001F385\u26C4\u2744\U0001F54E\U0001F383"
                    "\U0001F983\U0001F381\U0001F936\U0001F98C\U0001F514")

HEX_RE = re.compile(r"(?<![&\w])#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")
TRASH_RE = re.compile(r"\b(TODO|FIXME|XXX|HACK)\b")
LAUNDRY_RE = re.compile(
    r"\b(print\(|console\.log\(|System\.out\.println\(|fmt\.Println\(|"
    r"puts |echo |println!\()"
)
FLAG_RE = re.compile(r"\b(?:FEATURE|FF|FLAG|ENABLE)_[A-Z0-9_]+\b")
COMMENT_PREFIXES = ("#", "//", "/*", "*", "<!--", "--", ";")
ART_CHARS = set("/\\|_-=+*~^()<>[]{}.'`o@")


@dataclass
class Context:
    """The circumstances of an inspection, which the Board controls."""

    now: datetime = field(default_factory=datetime.now)
    collection_day: int = 4  # Friday (Monday == 0)
    max_lawn_height: int = 80
    drought_declared: bool = False
    holiday_notices: dict[str, str] = field(default_factory=dict)
    root: str = "."
    # Uncommitted path -> minutes it has been "parked on the street".
    street_parked: dict[str, int] = field(default_factory=dict)
    max_street_minutes: int = 30
    max_pet_weight_lbs: int = 15
    # Raw text of the file under inspection (some rules check line endings).
    current_text: str = ""


@dataclass
class Violation:
    rule: "Covenant"
    path: str
    line: int
    detail: str
    fine: float
    fingerprint: str = ""

    @property
    def where(self) -> str:
        return f"{self.path}:{self.line}" if self.line else self.path


Check = Callable[[str, list[str], Context, "Covenant"], Iterable[Violation]]


@dataclass
class Covenant:
    article: str
    title: str
    fine: float
    citations: list[str]
    description: str
    check: Check
    grudging: bool = False  # Federally or state preempted. Very upset.

    def violation(self, path, line, detail, fine=None, fp=""):
        return Violation(
            rule=self,
            path=path,
            line=line,
            detail=detail,
            fine=self.fine if fine is None else fine,
            fingerprint=fp or f"{self.article}|{path}|{detail}",
        )


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------

def _ext(path: str) -> str:
    return PurePath(path).suffix.lower()


def _comment_body(line: str) -> str | None:
    s = line.strip()
    for p in COMMENT_PREFIXES:
        if s.startswith(p):
            return s[len(p):].strip()
    return None


def _is_emoji(ch: str) -> bool:
    o = ord(ch)
    return 0x1F300 <= o <= 0x1FAFF or 0x2600 <= o <= 0x27BF


def _looks_like_chalk_art(body: str) -> bool:
    if len(body) < 6:
        return False
    art = sum(1 for c in body if c in ART_CHARS)
    strokes = sum(1 for c in body if c in "/\\|_")
    return art / len(body) >= 0.6 and strokes >= 2


def _expand(hexcode: str) -> str:
    h = hexcode.lower()
    if len(h) == 4:
        h = "#" + "".join(c * 2 for c in h[1:])
    return h


# --------------------------------------------------------------------------
# Articles
# --------------------------------------------------------------------------

def _lawn(path, lines, ctx, rule):
    if _ext(path) not in CODE_EXTS or ctx.drought_declared:
        return
    for i, line in enumerate(lines, 1):
        n = len(line.rstrip("\n"))
        if n > ctx.max_lawn_height:
            yield rule.violation(
                path, i,
                f"Grass measured at {n} columns; maximum is "
                f"{ctx.max_lawn_height}.",
            )


def _paint(path, lines, ctx, rule):
    if _ext(path) not in COLOR_EXTS:
        return
    for i, line in enumerate(lines, 1):
        for m in HEX_RE.finditer(line):
            color = _expand(m.group(0))
            if color not in APPROVED_PALETTE:
                yield rule.violation(
                    path, i,
                    f"Exterior color {m.group(0)} is not on the Approved "
                    f"Palette. Have you considered Greige No. 1?",
                )


def _front_porch(path, lines, ctx, rule):
    p = PurePath(path)
    if len(p.parts) != 1:
        return
    name = p.name
    if name in APPROVED_ROOT_STRUCTURES or name.startswith(".hoa"):
        return
    if name.lower().startswith(LIBRARY_NAMES):
        yield rule.violation(
            path, 0,
            "Book-sharing structure classified as front-yard storage "
            "under Rule 9.2.5. It may be moved to the community "
            "recreation area (docs/), roughly half a mile from your "
            "front door.",
        )
    else:
        yield rule.violation(
            path, 0, "Unpermitted structure in the front yard (repo root)."
        )


def _chalk(path, lines, ctx, rule):
    after_dark = ctx.now.hour >= 18
    for i, line in enumerate(lines, 1):
        body = _comment_body(line)
        if body is None:
            continue
        emoji = [c for c in body if _is_emoji(c) and c not in HOLIDAY_EMOJI]
        if emoji or _looks_like_chalk_art(body):
            note = ("Fine assessed: it is after nightfall."
                    if after_dark else
                    "Courtesy notice: wash it off by nightfall.")
            yield rule.violation(
                path, i, f"Decorative chalk in comment. {note}",
                fine=rule.fine if after_dark else 0.0,
            )


def _holiday(path, lines, ctx, rule):
    for i, line in enumerate(lines, 1):
        found = sorted({c for c in line if c in HOLIDAY_EMOJI})
        if not found:
            continue
        fp = f"{rule.article}|{path}|{''.join(found)}"
        noticed = ctx.holiday_notices.get(fp)
        if noticed is None:
            ctx.holiday_notices[fp] = ctx.now.date().isoformat()
            days = 0
        else:
            days = (ctx.now.date() - datetime.fromisoformat(noticed).date()
                    ).days
        if days > 7:
            detail = (f"Holiday decoration still up {days} days after "
                      f"written notice. Fine assessed.")
            fine = rule.fine
        else:
            detail = (f"Written notice of holiday decoration "
                      f"(day {days} of the 7-day grace period that "
                      f"Florida HB 1203 forces on us).")
            fine = 0.0
        yield rule.violation(path, i, detail, fine=fine, fp=fp)


def _trash(path, lines, ctx, rule):
    delta = (ctx.now.weekday() - ctx.collection_day) % 7
    if delta in (0, 1, 6):  # within 24h of collection day
        return
    for i, line in enumerate(lines, 1):
        m = TRASH_RE.search(line)
        if m:
            yield rule.violation(
                path, i,
                f"{m.group(1)} receptacle visible from the street outside "
                f"the 24-hour collection window.",
            )


def _laundry(path, lines, ctx, rule):
    if _ext(path) not in CODE_EXTS:
        return
    for i, line in enumerate(lines, 1):
        if LAUNDRY_RE.search(line):
            yield rule.violation(
                path, i,
                "Debug output hung out to dry in full view of the "
                "neighbors. The Board cannot fine you for this. The "
                "Board wants you to know it would like to.",
            )


def _flagpole(path, lines, ctx, rule):
    for i, line in enumerate(lines, 1):
        for m in FLAG_RE.finditer(line):
            name = m.group(0)
            if len(name) > 20:
                yield rule.violation(
                    path, i,
                    f"Flagpole '{name}' is {len(name)} ft tall. Flags are "
                    f"protected; poles over 20 ft are not.",
                )


def _dish(path, lines, ctx, rule):
    name = PurePath(path).name
    if name not in ("requirements.txt", "package.json", "Cargo.toml",
                    "go.mod", "Gemfile", "pom.xml"):
        return
    yield rule.violation(
        path, 0,
        "External reception devices (dependencies) detected. The FCC "
        "says the Board cannot stop you. The Board has noted your name.",
    )


def _boat(path, lines, ctx, rule):
    parts = PurePath(path).parts
    if "node_modules" in parts:
        yield rule.violation(
            path, 0,
            "Recreational vessel (node_modules) parked in the driveway. "
            "Boats are not protected by anyone.",
            fp=f"{rule.article}|node_modules",
        )
    if "vendor" in parts:
        yield rule.violation(
            path, 0,
            "Work truck (vendor/) parked in the driveway overnight. Florida "
            "HB 1203 protects work trucks. Like one Sarasota HOA, the "
            "Board's lawyer says the new law doesn't apply to our 1976 "
            "covenants.",
            fp=f"{rule.article}|vendor",
        )


SHED_NAMES = {"playground", "sandbox", "scratch", "experiments",
              "experimental", "tmp", "temp", "junk", "old", "backup",
              "backups", "attic", "wip"}


def _playhouse(path, lines, ctx, rule):
    parts = PurePath(path).parts[:-1]
    for i, d in enumerate(parts):
        if d.lower() in SHED_NAMES:
            shed = "/".join(parts[: i + 1]) + "/"
            yield rule.violation(
                shed, 0,
                f"Children's playhouse ({shed}) in the back yard. It looks "
                f"like a shed, and sheds are prohibited.",
                fp=f"{rule.article}|{shed}",
            )
            return


def _pet_weight(path, lines, ctx, rule):
    if _ext(path) not in CODE_EXTS:
        return
    lbs = len(lines) // 100
    if lbs > ctx.max_pet_weight_lbs:
        yield rule.violation(
            path, 0,
            f"Pet weighs {lbs} lbs ({len(lines):,} lines at 100 lines per "
            f"pound). The limit is {ctx.max_pet_weight_lbs} lbs. The pet "
            f"must be rehomed (split into smaller modules).",
        )


BADGE_RE = re.compile(
    r"!\[[^\]]*\]\([^)]*(shields\.io|badgen|badge|travis-ci|codecov|"
    r"coveralls|circleci)[^)]*\)", re.I)


def election_day(year: int):
    """US general election: the Tuesday after the first Monday in
    November. The Board observes it every year, to be safe."""
    from datetime import date, timedelta
    d = date(year, 11, 2)
    while d.weekday() != 1:
        d += timedelta(days=1)
    return d


def sign_season(today) -> bool:
    """Texas lets owners display political signs from 90 days before an
    election through 10 days after it."""
    from datetime import timedelta
    for y in (today.year - 1, today.year):
        e = election_day(y)
        if e - timedelta(days=90) <= today <= e + timedelta(days=10):
            return True
    return False


def _yard_signs(path, lines, ctx, rule):
    if not PurePath(path).name.lower().startswith("readme"):
        return
    if sign_season(ctx.now.date()):
        return
    for i, line in enumerate(lines, 1):
        n = len(BADGE_RE.findall(line))
        if n:
            yield rule.violation(
                path, i,
                f"{n} yard sign(s) (README badges) on display outside "
                f"election season. Signs are allowed from 90 days before "
                f"an election to 10 days after.",
                fine=rule.fine * n,
            )


EXCEPT_RE = re.compile(r"^\s*except\b[^:]*:\s*(pass)?\s*$")
EMPTY_CATCH_RE = re.compile(r"\bcatch\s*(\([^)]*\))?\s*\{\s*\}")


def _shutters(path, lines, ctx, rule):
    if _ext(path) not in CODE_EXTS:
        return
    for i, line in enumerate(lines, 1):
        hit = False
        m = EXCEPT_RE.match(line)
        if m:
            if m.group(1):
                hit = True
            else:
                nxt = next((x.strip() for x in lines[i:] if x.strip()), "")
                hit = nxt == "pass"
        elif EMPTY_CATCH_RE.search(line):
            hit = True
        if hit:
            yield rule.violation(
                path, i,
                "Storm shutters (an empty exception handler) left closed "
                "long after the storm. Neighbors cannot tell if anyone "
                "lives here.",
            )


def _windows(path, lines, ctx, rule):
    n = ctx.current_text.count("\r\n")
    if n:
        yield rule.violation(
            path, 0,
            f"{n:,} Windows-style line endings. Your windows do not match "
            f"the neighbors' (\\n). Replace them so they match.",
        )


def _garage_doors(path, lines, ctx, rule):
    now = ctx.now
    if now.weekday() >= 5 or not 9 <= now.hour < 17:
        return
    parts = PurePath(path).parts
    if len(parts) > 1 and parts[0].startswith(".") and parts[0] != ".git":
        door = parts[0] + "/"
        yield rule.violation(
            door, 0,
            f"Garage door ({door}, a hidden directory) closed during "
            f"business hours. Garage doors must stay open from 9 to 5 so "
            f"the Board can confirm nobody is living in there.",
            fp=f"{rule.article}|{door}",
        )


def _street_parking(path, lines, ctx, rule):
    minutes = ctx.street_parked.get(path)
    if minutes is None or minutes <= ctx.max_street_minutes:
        return
    yield rule.violation(
        path, 0,
        f"Vehicle (uncommitted change) parked on the street for "
        f"{minutes} minutes. The limit is {ctx.max_street_minutes}. "
        f"Vehicles belong in the garage (commit it).",
        fp=f"{rule.article}|{path}",
    )


def parked_minutes(root: str, now: datetime) -> dict[str, int]:
    """Ask git which files are modified or untracked, and how long each
    has been sitting there. Staged files are in the driveway, which the
    Board tolerates for now."""
    import subprocess

    try:
        r = subprocess.run(
            ["git", "status", "--porcelain", "-uall"],
            capture_output=True, text=True, cwd=root, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        return {}
    parked: dict[str, int] = {}
    for line in r.stdout.splitlines():
        if len(line) < 4:
            continue
        xy, path = line[:2], line[3:]
        if " -> " in path:
            path = path.split(" -> ", 1)[1]
        path = path.strip('"')
        if xy != "??" and xy[1] not in "MT":
            continue
        try:
            mtime = os.path.getmtime(os.path.join(root, path))
        except OSError:
            continue
        parked[path] = int((now.timestamp() - mtime) // 60)
    return parked


COVENANTS: list[Covenant] = [
    Covenant(
        "I", "Lawn Height", 25.00, ["lawn_charlotte", "ca_4735"],
        "Lines of code are grass. Grass over the maximum height is fined "
        "per blade, per inspection. Exempt during a declared drought "
        "(HOA_DROUGHT=1), because California made it the law.",
        _lawn,
    ),
    Covenant(
        "II", "Approved Exterior Palette", 1000.00, ["mooresville_paint"],
        "Only colors from the Approved Palette may appear on any exterior "
        "surface (CSS, SVG, HTML, config). Enforcement may be selective.",
        _paint,
    ),
    Covenant(
        "III", "Front Porch Storage (Rule 9.2.5)", 50.00,
        ["little_free_library"],
        "No unpermitted structures in the front yard (repo root). "
        "READMEs are Little Free Libraries, and Little Free Libraries "
        "are storage.",
        _front_porch,
    ),
    Covenant(
        "IV", "Chalk & Graffiti", 100.00, ["chalk_alabama", "chalk_peoria"],
        "Emoji and ASCII art in comments are driveway chalk. Wash them "
        "off by nightfall (18:00 local) or be fined.",
        _chalk,
    ),
    Covenant(
        "V", "Holiday Decorations", 250.00, ["morris", "morris_2019",
                                             "fl_hb1203"],
        "Festive emoji get written notice. Fines start once a decoration "
        "has stayed up seven days past notice.",
        _holiday,
    ),
    Covenant(
        "VI", "Refuse Receptacles", 50.00, ["fl_hb1203", "fl_hb1203_politics"],
        "TODO/FIXME/XXX/HACK markers are trash cans. They may only be "
        "visible within 24 hours of collection day (Friday).",
        _trash,
    ),
    Covenant(
        "VII", "Clotheslines", 0.00, ["fl_163_04"],
        "Debug print statements are laundry. Florida's right-to-dry law "
        "keeps the Board from banning them, so it files a complaint "
        "instead.",
        _laundry, grudging=True,
    ),
    Covenant(
        "VIII", "Flags & Flagpoles", 100.00, ["flag_act", "fl_720_304",
                                              "barfoot"],
        "Feature flags are protected. Flagpoles (flag names) taller than "
        "20 characters are a reasonable time, place, and manner "
        "restriction.",
        _flagpole,
    ),
    Covenant(
        "IX", "Satellite Dishes", 0.00, ["otard"],
        "Dependency manifests are satellite dishes. Federally preempted. "
        "The Board is taking notes.",
        _dish, grudging=True,
    ),
    Covenant(
        "X", "Boats & Recreational Vehicles", 200.00, ["fl_hb1203",
                                                       "meadows_trucks"],
        "node_modules is a boat. vendor/ is a work truck. Florida law "
        "protects work trucks; the Board, like one Sarasota HOA, has "
        "decided the law doesn't apply to it. Neither may park in the "
        "driveway.",
        _boat,
    ),
    Covenant(
        "XI", "Street Parking", 75.00, ["rj_driveway", "fl_hb1203"],
        "Uncommitted changes are vehicles parked on the street. No "
        "vehicle may stay on the street more than 30 minutes. Vehicles "
        "belong in the garage (committed). The driveway (staging area) "
        "is tolerated, for now.",
        _street_parking,
    ),
    Covenant(
        "XII", "Playhouses & Sheds", 25.00, ["playhouse_rockhill",
                                             "playset_hud"],
        "Directories named playground, sandbox, scratch, experiments, tmp, "
        "old, backup, wip and so on are children's playhouses. They look "
        "like sheds. Sheds are prohibited. $25 per day.",
        _playhouse,
    ),
    Covenant(
        "XIII", "Pet Weight Limit", 100.00, ["san_vicente_dog"],
        "Source files are pets, weighed at 100 lines per pound. No pet may "
        "weigh more than 15 lbs (1,500 lines).",
        _pet_weight,
    ),
    Covenant(
        "XIV", "Yard Signs", 25.00, ["tx_political_signs"],
        "README badges are yard signs. They may be displayed only from 90 "
        "days before an election to 10 days after. $25 per sign.",
        _yard_signs,
    ),
    Covenant(
        "XV", "Storm Shutters", 50.00, ["shutters_san_marino"],
        "Empty exception handlers (bare 'except: pass', empty catch "
        "blocks) are storm shutters left closed after the storm.",
        _shutters,
    ),
    Covenant(
        "XVI", "Matching Windows", 100.00, ["windows_charlotte"],
        "Files with Windows (CRLF) line endings have windows that don't "
        "match the neighbors'. $100 per day.",
        _windows,
    ),
    Covenant(
        "XVII", "Garage Doors", 200.00, ["garage_auburn"],
        "Hidden root directories (.github/, .vscode/, ...) are garage "
        "doors. During business hours (Mon-Fri, 9-5) they must stay "
        "open. They are hidden, so they are closed.",
        _garage_doors,
    ),
]


def by_article(article: str) -> Covenant:
    for c in COVENANTS:
        if c.article == article:
            return c
    raise KeyError(article)


def inspect_file(rel_path: str, text: str, ctx: Context) -> list[Violation]:
    lines = text.splitlines()
    ctx.current_text = text
    out: list[Violation] = []
    for rule in COVENANTS:
        out.extend(rule.check(rel_path, lines, ctx, rule))
    return out


SKIP_DIRS = {".git", ".hoa", "__pycache__", ".venv", "venv", ".mypy_cache",
             ".pytest_cache", "dist", "build"}


def walk(root: str, paths: list[str] | None = None) -> Iterable[str]:
    """Yield repo-relative paths to inspect. node_modules is reported
    once and never entered, because nobody wants to go in there."""
    targets = paths or ["."]
    for t in targets:
        full = os.path.join(root, t)
        if os.path.isfile(full):
            rel = os.path.relpath(full, root)
            if not SKIP_DIRS.intersection(PurePath(rel).parts):
                yield rel
            continue
        for dirpath, dirnames, filenames in os.walk(full):
            if "node_modules" in dirnames:
                dirnames.remove("node_modules")
                yield os.path.relpath(
                    os.path.join(dirpath, "node_modules"), root)
            dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
            for f in sorted(filenames):
                yield os.path.relpath(os.path.join(dirpath, f), root)


def read_text(full_path: str) -> str | None:
    try:
        if os.path.isdir(full_path):
            return ""
        if os.path.getsize(full_path) > 1_000_000:
            return None
        # newline="" keeps CRLF intact for Article XVI.
        with open(full_path, encoding="utf-8", newline="") as fh:
            return fh.read()
    except (UnicodeDecodeError, OSError):
        return None
