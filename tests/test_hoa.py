import tempfile
import unittest
from datetime import datetime

from hoa import board, citations, covenants
from hoa.ledger import FORECLOSURE_THRESHOLD, Ledger

FRIDAY = datetime(2026, 12, 11, 10, 0)    # collection day
TUESDAY = datetime(2026, 12, 8, 10, 0)
TUESDAY_NIGHT = datetime(2026, 12, 8, 21, 0)


def arts(violations):
    return sorted({v.rule.article for v in violations})


def inspect(path, text, now=TUESDAY, **kw):
    ctx = covenants.Context(now=now, **kw)
    return covenants.inspect_file(path, text, ctx)


class CovenantTests(unittest.TestCase):
    def test_every_citation_exists(self):
        for c in covenants.COVENANTS:
            for key in c.citations:
                self.assertIn(key, citations.CITATIONS)
                self.assertTrue(citations.get(key).url.startswith("http"))

    def test_lawn_height(self):
        v = inspect("src/a.py", "x = 1\n" + "y" * 81 + "\n")
        self.assertEqual(arts(v), ["I"])
        self.assertEqual(v[0].line, 2)

    def test_drought_suspends_lawn(self):
        v = inspect("src/a.py", "y" * 200, drought_declared=True)
        self.assertEqual(v, [])

    def test_paint_palette(self):
        v = inspect("site/x.css", "a { color: #ff0000; }\n"
                                  "b { color: #D6CFC4; }\n")
        self.assertEqual([x.line for x in v], [1])
        self.assertEqual(v[0].fine, 1000.0)

    def test_html_entities_are_not_paint(self):
        self.assertEqual(inspect("site/x.html", "&#123; ok"), [])

    def test_readme_is_a_little_free_library(self):
        v = inspect("README.md", "hello")
        self.assertEqual(arts(v), ["III"])
        self.assertIn("9.2.5", v[0].detail)
        self.assertEqual(inspect("LICENSE", "MIT"), [])
        self.assertEqual(inspect("docs/README.md", "hi"), [])

    def test_trash_cans_allowed_near_collection_day(self):
        src = "x = 1  # TODO: fix\n"
        self.assertEqual(arts(inspect("src/a.py", src, now=TUESDAY)),
                         ["VI"])
        self.assertEqual(inspect("src/a.py", src, now=FRIDAY), [])

    def test_chalk_is_free_until_nightfall(self):
        src = "# nice work \U0001F600\n"
        day = inspect("src/a.py", src, now=TUESDAY)
        night = inspect("src/a.py", src, now=TUESDAY_NIGHT)
        self.assertEqual(day[0].fine, 0.0)
        self.assertEqual(night[0].fine, 100.0)

    def test_ascii_art_is_chalk(self):
        v = inspect("src/a.py", "#  /\\_/\\  ( o.o )  > ^ <\n")
        self.assertEqual(arts(v), ["IV"])

    def test_holiday_grace_period(self):
        notices = {}
        src = "msg = 'happy holidays \U0001F384'\n"
        first = inspect("src/a.py", src, now=datetime(2026, 12, 1),
                        holiday_notices=notices)
        self.assertEqual(first[0].fine, 0.0)
        later = inspect("src/a.py", src, now=datetime(2026, 12, 10),
                        holiday_notices=notices)
        self.assertEqual(later[0].fine, 250.0)

    def test_laundry_is_preempted(self):
        v = inspect("src/a.py", "print('debug')\n")
        self.assertEqual(arts(v), ["VII"])
        self.assertTrue(v[0].rule.grudging)
        self.assertEqual(v[0].fine, 0.0)

    def test_flagpole_height(self):
        self.assertEqual(inspect("src/a.py", "FEATURE_DARK = 1\n"), [])
        v = inspect("src/a.py", "FEATURE_EXTREMELY_TALL_POLE = 1\n")
        self.assertEqual(arts(v), ["VIII"])

    def test_street_parking_limit(self):
        self.assertEqual(
            inspect("src/a.py", "x = 1\n", street_parked={"src/a.py": 29}),
            [])
        v = inspect("src/a.py", "x = 1\n", street_parked={"src/a.py": 45})
        self.assertEqual(arts(v), ["XI"])
        self.assertIn("45 minutes", v[0].detail)

    def test_parked_minutes_reads_git(self):
        import os
        import subprocess
        import time
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["git", "init", "-q"], cwd=d, check=True)
            for name in ("old.py", "new.py"):
                with open(os.path.join(d, name), "w") as fh:
                    fh.write("x = 1\n")
            hour_ago = time.time() - 3600
            os.utime(os.path.join(d, "old.py"), (hour_ago, hour_ago))
            parked = covenants.parked_minutes(d, datetime.now())
            self.assertGreaterEqual(parked["old.py"], 59)
            self.assertLess(parked["new.py"], 2)

    def test_vendor_is_a_work_truck_the_board_ignores_the_law_on(self):
        v = inspect("vendor/lib/x.go", "package x\n")
        self.assertEqual(arts(v), ["X"])
        self.assertIn("1976", v[0].detail)

    def test_playhouse_looks_like_a_shed(self):
        v = inspect("src/sandbox/try.py", "x = 1\n")
        self.assertEqual(arts(v), ["XII"])
        self.assertEqual(v[0].path, "src/sandbox/")
        self.assertEqual(inspect("src/sandboxes.py", "x = 1\n"), [])

    def test_pet_weight_limit(self):
        self.assertEqual(inspect("src/a.py", "x = 1\n" * 1500), [])
        v = inspect("src/a.py", "x = 1\n" * 5500)
        self.assertEqual(arts(v), ["XIII"])
        self.assertIn("55 lbs", v[0].detail)

    def test_yard_signs_only_in_election_season(self):
        readme = "# hi\n![CI](https://img.shields.io/badge/ci-ok-green)\n"
        self.assertEqual(arts(inspect("README.md", readme)), ["III", "XIV"])
        october = datetime(2026, 10, 15, 10, 0)
        self.assertEqual(arts(inspect("README.md", readme, now=october)),
                         ["III"])
        self.assertEqual(covenants.election_day(2026).isoformat(),
                         "2026-11-03")

    def test_storm_shutters(self):
        py = "try:\n    go()\nexcept Exception:\n    pass\n"
        self.assertEqual(arts(inspect("src/a.py", py)), ["XV"])
        self.assertEqual(arts(inspect("src/a.js", "try { f() } catch (e) {}\n")),
                         ["XV"])
        ok = "try:\n    go()\nexcept ValueError:\n    log()\n"
        self.assertEqual(inspect("src/a.py", ok), [])

    def test_windows_must_match(self):
        v = inspect("src/a.py", "x = 1\r\ny = 2\r\n")
        self.assertEqual(arts(v), ["XVI"])
        self.assertEqual(inspect("src/a.py", "x = 1\ny = 2\n"), [])

    def test_garage_doors_open_during_business_hours(self):
        self.assertEqual(arts(inspect(".github/workflows/ci.yml", "on: push\n")),
                         ["XVII"])
        saturday = datetime(2026, 12, 12, 10, 0)
        self.assertEqual(inspect(".github/workflows/ci.yml", "on: push\n",
                                 now=saturday), [])
        self.assertEqual(inspect(".github/workflows/ci.yml", "on: push\n",
                                 now=TUESDAY_NIGHT), [])

    def test_node_modules_is_a_boat(self):
        v = inspect("web/node_modules", "")
        self.assertEqual(arts(v), ["X"])


class WalkTests(unittest.TestCase):
    def test_board_records_are_never_inspected(self):
        import os
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, ".hoa"))
            open(os.path.join(d, ".hoa", "ledger.json"), "w").close()
            open(os.path.join(d, "a.py"), "w").close()
            got = list(covenants.walk(d, [".hoa/ledger.json", "a.py"]))
            self.assertEqual(got, ["a.py"])


class LedgerTests(unittest.TestCase):
    def test_fines_once_per_day_with_letter_fee(self):
        with tempfile.TemporaryDirectory() as d:
            led = Ledger.load(d)
            kw = dict(article="II", where="a.css:1", detail="x",
                      amount=100.0, fingerprint="fp", now=TUESDAY)
            self.assertIsNotNone(led.assess(**kw))
            self.assertIsNone(led.assess(**kw))
            self.assertEqual(led.balance, 135.0)

    def test_foreclosure_and_election(self):
        with tempfile.TemporaryDirectory() as d:
            led = Ledger.load(d)
            led.assess(article="II", where="a", detail="x",
                       amount=FORECLOSURE_THRESHOLD, fingerprint="f",
                       now=TUESDAY)
            self.assertTrue(led.foreclosed)
            led.save()
            led = Ledger.load(d)
            led.waive_all()
            self.assertFalse(led.foreclosed)

    def test_payment_includes_convenience_fee(self):
        with tempfile.TemporaryDirectory() as d:
            led = Ledger.load(d)
            led.charge("thing", 100.0, TUESDAY)
            led.pay(100.0, TUESDAY)
            self.assertEqual(led.balance, 4.95)


class BoardTests(unittest.TestCase):
    def test_there_is_a_karen(self):
        self.assertTrue(any(m.name.startswith("Karen")
                            for m in board.BOARD.values()))

    def test_vp_always_agrees_with_president(self):
        for text in ("add dark mode", "make it beige", "rewrite in rust"):
            r = board.convene(text, now=TUESDAY)
            self.assertEqual(r.votes["vice_president"],
                             r.votes["president"])

    def test_rulings_are_deterministic(self):
        a = board.convene("add tests", now=TUESDAY)
        b = board.convene("add tests", now=TUESDAY)
        self.assertEqual(a.outcome, b.outcome)

    def test_treasurer_only_shows_up_for_money(self):
        self.assertEqual(
            board.convene("dark mode", now=TUESDAY).votes["treasurer"],
            board.ABSENT)
        self.assertEqual(
            board.convene("raise dues", now=TUESDAY).votes["treasurer"],
            board.NAY)


if __name__ == "__main__":
    unittest.main()
