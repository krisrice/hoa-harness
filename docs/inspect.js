/* Whispering Pines ROA: Remote Architectural Review ("Report a Neighbor").
   Walks a public GitHub repository using GitHub's public API and applies
   a JavaScript port of the Covenants in hoa/covenants.py. Runs entirely in
   the visitor's browser. */
(function () {
  "use strict";

  var $ = function (sel) { return document.querySelector(sel); };
  var form = $("#inspect-form");
  if (!form) return;

  var API = "https://api.github.com";
  var RAW = "https://raw.githubusercontent.com";
  var SAMPLE = 40;
  var MAX_BYTES = 150000;
  var LETTER_FEE = 35;
  var THRESHOLD = 977.55;

  var money = function (x) {
    return "$" + x.toLocaleString("en-US",
      { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  };
  var esc = function (s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;")
      .replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  };
  var hoa = window.WPROA || {};  // charge/toast/slam from app.js

  /* ------------------------------------------------------------------
     The Covenants (ported from hoa/covenants.py)
     ---------------------------------------------------------------- */
  var APPROVED = ["#d6cfc4", "#cfc6b8", "#bfb5a5", "#e8e2d6", "#f4f1ea",
                  "#a39e93", "#5c574f", "#2f2c28", "#8b1e1e"];
  var CODE_EXTS = ["py", "js", "ts", "jsx", "tsx", "go", "rs", "java", "c", "h",
    "cpp", "hpp", "cs", "rb", "php", "sh", "kt", "swift", "scala", "lua", "sql",
    "css", "scss", "less", "vue"];
  var COLOR_EXTS = ["css", "scss", "sass", "less", "html", "htm", "svg", "js",
    "ts", "jsx", "tsx", "vue", "json", "toml", "yaml", "yml"];
  var APPROVED_ROOT = ["LICENSE", "LICENSE.md", "LICENSE.txt", ".gitignore",
    ".gitattributes", "pyproject.toml", "setup.cfg", "setup.py", "package.json",
    "package-lock.json", "Makefile", "Cargo.toml", "Cargo.lock", "go.mod",
    "go.sum", ".editorconfig", "requirements.txt", "tsconfig.json"];
  var LIBRARY = ["readme", "contributing", "changelog", "docs"];
  var MANIFESTS = ["requirements.txt", "package.json", "Cargo.toml", "go.mod",
                   "Gemfile", "pom.xml"];
  var HOLIDAY = ["🎄", "🎅", "⛄", "❄", "🕎",
    "🎃", "🦃", "🎁", "🤶", "🦌",
    "🔔"];
  var COMMENT = ["#", "//", "/*", "*", "<!--", "--", ";"];
  var ART_CHARS = "/\\|_-=+*~^()<>[]{}.'`o@";

  var HEX_RE = /(^|[^&\w])(#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3}))\b/g;
  var TRASH_RE = /\b(TODO|FIXME|XXX|HACK)\b/;
  var LAUNDRY_RE = /\b(print\(|console\.log\(|System\.out\.println\(|fmt\.Println\(|puts |echo |println!\()/;
  var FLAG_RE = /\b(?:FEATURE|FF|FLAG|ENABLE)_[A-Z0-9_]+\b/g;

  var ARTICLES = {
    "I": { title: "Lawn Height", fine: 25 },
    "II": { title: "Approved Exterior Palette", fine: 1000 },
    "III": { title: "Front Porch Storage (Rule 9.2.5)", fine: 50 },
    "IV": { title: "Chalk & Graffiti", fine: 100 },
    "V": { title: "Holiday Decorations", fine: 250 },
    "VI": { title: "Refuse Receptacles", fine: 50 },
    "VII": { title: "Clotheslines", fine: 0, grudging: true },
    "VIII": { title: "Flags & Flagpoles", fine: 100 },
    "IX": { title: "Satellite Dishes", fine: 0, grudging: true },
    "X": { title: "Boats & RVs", fine: 200 },
    "XI": { title: "Street Parking", fine: 75 },
    "XII": { title: "Playhouses & Sheds", fine: 25 },
    "XIII": { title: "Pet Weight Limit", fine: 100 },
    "XIV": { title: "Yard Signs", fine: 25 },
    "XV": { title: "Storm Shutters", fine: 50 },
    "XVI": { title: "Matching Windows", fine: 100 },
    "XVII": { title: "Garage Doors", fine: 200 }
  };
  var ORDER = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI",
               "XII", "XIII", "XIV", "XV", "XVI", "XVII"];
  var SHEDS = ["playground", "sandbox", "scratch", "experiments", "experimental",
    "tmp", "temp", "junk", "old", "backup", "backups", "attic", "wip"];
  var BADGE_RE = /!\[[^\]]*\]\([^)]*(shields\.io|badgen|badge|travis-ci|codecov|coveralls|circleci)[^)]*\)/gi;
  var EXCEPT_RE = /^\s*except\b[^:]*:\s*(pass)?\s*$/;
  var EMPTY_CATCH_RE = /\bcatch\s*(\([^)]*\))?\s*\{\s*\}/;

  // US general election: Tuesday after the first Monday in November.
  function electionDay(year) {
    var d = new Date(year, 10, 2);
    while (d.getDay() !== 2) d.setDate(d.getDate() + 1);
    return d;
  }
  // Texas: political signs allowed from 90 days before to 10 days after.
  function signSeason(now) {
    var day = 86400000;
    var today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
    return [now.getFullYear() - 1, now.getFullYear()].some(function (y) {
      var e = electionDay(y).getTime();
      return today.getTime() >= e - 90 * day && today.getTime() <= e + 10 * day;
    });
  }

  function ext(path) {
    var name = path.split("/").pop();
    var i = name.lastIndexOf(".");
    return i > 0 ? name.slice(i + 1).toLowerCase() : "";
  }
  function expand(hex) {
    hex = hex.toLowerCase();
    return hex.length === 4 ? "#" + hex[1] + hex[1] + hex[2] + hex[2] + hex[3] + hex[3] : hex;
  }
  function commentBody(line) {
    var s = line.trim();
    for (var i = 0; i < COMMENT.length; i++) {
      if (s.indexOf(COMMENT[i]) === 0) return s.slice(COMMENT[i].length).trim();
    }
    return null;
  }
  function isEmoji(ch) {
    var o = ch.codePointAt(0);
    return (o >= 0x1F300 && o <= 0x1FAFF) || (o >= 0x2600 && o <= 0x27BF);
  }
  function chalkArt(body) {
    if (body.length < 6) return false;
    var art = 0, strokes = 0;
    for (var i = 0; i < body.length; i++) {
      if (ART_CHARS.indexOf(body[i]) !== -1) art++;
      if ("/\\|_".indexOf(body[i]) !== -1) strokes++;
    }
    return art / body.length >= 0.6 && strokes >= 2;
  }

  function v(article, path, line, detail, snippet, fine) {
    var a = ARTICLES[article];
    return { article: article, path: path, line: line || 0, detail: detail,
             snippet: snippet || "", fine: fine === undefined ? a.fine : fine };
  }

  function inspectText(path, text, now) {
    var out = [];
    var e = ext(path);
    var lines = text.split(/\r?\n/);
    var afterDark = now.getHours() >= 18;
    var dow = (now.getDay() + 6) % 7;            // Monday == 0
    var delta = ((dow - 4) % 7 + 7) % 7;         // collection day: Friday
    var trashOk = delta === 0 || delta === 1 || delta === 6;
    var isCode = CODE_EXTS.indexOf(e) !== -1;
    var isColor = COLOR_EXTS.indexOf(e) !== -1;

    lines.forEach(function (line, idx) {
      var n = idx + 1, m;
      if (isCode && line.length > 80) {
        out.push(v("I", path, n, "Grass measured at " + line.length +
          " columns; maximum is 80.", line));
      }
      if (isColor) {
        HEX_RE.lastIndex = 0;
        while ((m = HEX_RE.exec(line))) {
          if (APPROVED.indexOf(expand(m[2])) === -1) {
            out.push(v("II", path, n, "Exterior color " + m[2] +
              " is not on the Approved Palette. Have you considered Greige No. 1?", line));
          }
        }
      }
      var body = commentBody(line);
      if (body !== null) {
        var chars = Array.from(body);
        var emoji = chars.some(function (c) { return isEmoji(c) && HOLIDAY.indexOf(c) === -1; });
        if (emoji || chalkArt(body)) {
          out.push(v("IV", path, n, "Decorative chalk in comment. " +
            (afterDark ? "Fine assessed: it is after nightfall." :
                         "Courtesy notice: wash it off by nightfall."),
            line, afterDark ? 100 : 0));
        }
      }
      if (HOLIDAY.some(function (h) { return line.indexOf(h) !== -1; })) {
        out.push(v("V", path, n, "Written notice of holiday decoration " +
          "(day 0 of the 7-day grace period Florida forces on us).", line, 0));
      }
      if (!trashOk && (m = TRASH_RE.exec(line))) {
        out.push(v("VI", path, n, m[1] + " receptacle visible from the street " +
          "outside the 24-hour collection window.", line));
      }
      if (isCode && LAUNDRY_RE.test(line)) {
        out.push(v("VII", path, n, "Debug output hung out to dry. The Board " +
          "cannot fine you for this. The Board would like to.", line));
      }
      FLAG_RE.lastIndex = 0;
      while ((m = FLAG_RE.exec(line))) {
        if (m[0].length > 20) {
          out.push(v("VIII", path, n, "Flagpole '" + m[0] + "' is " + m[0].length +
            " ft tall. Flags are protected; poles over 20 ft are not.", line));
        }
      }
      if (isCode) {
        var shut = false, em = EXCEPT_RE.exec(line);
        if (em) {
          if (em[1]) shut = true;
          else {
            for (var j = idx + 1; j < lines.length; j++) {
              if (lines[j].trim()) { shut = lines[j].trim() === "pass"; break; }
            }
          }
        } else if (EMPTY_CATCH_RE.test(line)) shut = true;
        if (shut) {
          out.push(v("XV", path, n, "Storm shutters (an empty exception handler) " +
            "left closed long after the storm. Neighbors cannot tell if anyone lives here.", line));
        }
      }
      var name = path.split("/").pop().toLowerCase();
      if (name.indexOf("readme") === 0 && !signSeason(now)) {
        var signs = (line.match(BADGE_RE) || []).length;
        if (signs) {
          out.push(v("XIV", path, n, signs + " yard sign(s) (README badges) on display " +
            "outside election season. Signs are allowed from 90 days before an election " +
            "to 10 days after.", line, 25 * signs));
        }
      }
    });
    var lbs = Math.floor(lines.length / 100);
    if (isCode && lbs > 15) {
      out.push(v("XIII", path, 0, "Pet weighs " + lbs + " lbs (" +
        lines.length.toLocaleString("en-US") + " lines at 100 lines per pound). The limit " +
        "is 15 lbs. The pet must be rehomed (split into smaller modules)."));
    }
    var crlf = (text.match(/\r\n/g) || []).length;
    if (crlf) {
      out.push(v("XVI", path, 0, crlf.toLocaleString("en-US") + " Windows-style line " +
        "endings. Your windows do not match the neighbors' (\\n). Replace them so they match."));
    }
    return out;
  }

  function inspectTree(paths, now) {
    var out = [];
    var boat = false, truck = false, sheds = {}, doors = {};
    var businessHours = now && now.getDay() >= 1 && now.getDay() <= 5 &&
      now.getHours() >= 9 && now.getHours() < 17;
    paths.forEach(function (p) {
      var parts = p.split("/");
      var name = parts[parts.length - 1];
      if (parts.length === 1 && APPROVED_ROOT.indexOf(name) === -1) {
        var lower = name.toLowerCase();
        var lib = LIBRARY.some(function (l) { return lower.indexOf(l) === 0; });
        out.push(v("III", p, 0, lib ?
          "Book-sharing structure classified as front-yard storage under Rule 9.2.5. " +
          "It may be relocated to the recreation area (docs/), half a mile away." :
          "Unpermitted structure in the front yard (repo root)."));
      }
      if (MANIFESTS.indexOf(name) !== -1) {
        out.push(v("IX", p, 0, "External reception device (dependencies). The FCC " +
          "says the Board cannot stop you. The Board has noted the owner's name."));
      }
      if (!boat && parts.indexOf("node_modules") !== -1) {
        boat = true;
        out.push(v("X", "node_modules/", 0, "Recreational vessel (node_modules) " +
          "parked in the driveway and committed to the repo. The neighbors can see it from space."));
      }
      if (!truck && parts.indexOf("vendor") !== -1) {
        truck = true;
        out.push(v("X", "vendor/", 0, "Work truck (vendor/) parked in the driveway " +
          "overnight. Florida HB 1203 protects work trucks. Like one Sarasota HOA, the " +
          "Board's lawyer says the new law doesn't apply to our 1976 covenants."));
      }
      for (var i = 0; i < parts.length - 1; i++) {
        if (SHEDS.indexOf(parts[i].toLowerCase()) !== -1) {
          var shed = parts.slice(0, i + 1).join("/") + "/";
          if (!sheds[shed]) {
            sheds[shed] = 1;
            out.push(v("XII", shed, 0, "Children's playhouse (" + shed + ") in the " +
              "back yard. It looks like a shed, and sheds are prohibited."));
          }
          break;
        }
      }
      if (businessHours && parts.length > 1 && parts[0].charAt(0) === "." &&
          parts[0] !== ".git" && !doors[parts[0]]) {
        doors[parts[0]] = 1;
        out.push(v("XVII", parts[0] + "/", 0, "Garage door (" + parts[0] + "/, a " +
          "hidden directory) closed during business hours. Garage doors must stay open " +
          "from 9 to 5 so the Board can confirm nobody is living in there."));
      }
    });
    return out;
  }

  function inspectPulls(pulls, now) {
    return pulls.map(function (pr) {
      var mins = Math.floor((now - new Date(pr.created_at)) / 60000);
      var dur = mins < 120 ? mins + " minutes" :
                mins < 2880 ? Math.floor(mins / 60) + " hours" :
                Math.floor(mins / 1440).toLocaleString("en-US") + " days";
      if (mins <= 30) return null;
      return v("XI", "PR #" + pr.number, 0, "Vehicle (open pull request) parked on " +
        "the street for " + dur + ". The limit is 30 minutes. Vehicles belong in " +
        "the garage (merged or closed).", pr.title);
    }).filter(Boolean);
  }

  /* ------------------------------------------------------------------
     GitHub
     ---------------------------------------------------------------- */
  function parseRepo(input) {
    var s = input.trim().replace(/\.git$/, "").replace(/\/+$/, "");
    var m = s.match(/^(?:https?:\/\/)?(?:www\.)?github\.com[\/:]([\w.-]+)\/([\w.-]+)/i) ||
            s.match(/^git@github\.com:([\w.-]+)\/([\w.-]+)/i) ||
            s.match(/^([\w.-]+)\/([\w.-]+)$/);
    if (!m) return null;
    return { owner: m[1], repo: m[2].replace(/\.git$/, "") };
  }

  function RateLimit(reset) { this.reset = reset; }
  function NotFound() {}

  function api(path) {
    return fetch(API + path, { headers: { Accept: "application/vnd.github+json" } })
      .then(function (r) {
        if (r.status === 404) throw new NotFound();
        if (r.status === 403 || r.status === 429) {
          throw new RateLimit(Number(r.headers.get("x-ratelimit-reset")) || 0);
        }
        if (!r.ok) throw new Error("GitHub returned " + r.status);
        return r.json();
      });
  }

  function raw(o, r, sha, path) {
    var url = RAW + "/" + encodeURIComponent(o) + "/" + encodeURIComponent(r) + "/" +
      sha + "/" + path.split("/").map(encodeURIComponent).join("/");
    return fetch(url).then(function (res) {
      if (!res.ok) return null;
      return res.text();
    }).then(function (t) {
      if (t === null || t.indexOf("\u0000") !== -1) return null;
      return t;
    }).catch(function () { return null; });
  }

  function pool(items, limit, fn) {
    var i = 0, results = new Array(items.length);
    function worker() {
      if (i >= items.length) return Promise.resolve();
      var idx = i++;
      return fn(items[idx]).then(function (res) { results[idx] = res; return worker(); });
    }
    var workers = [];
    for (var k = 0; k < Math.min(limit, items.length); k++) workers.push(worker());
    return Promise.all(workers).then(function () { return results; });
  }

  function pickSample(blobs) {
    var cands = blobs.filter(function (b) {
      var e = ext(b.path);
      return (CODE_EXTS.indexOf(e) !== -1 || COLOR_EXTS.indexOf(e) !== -1 ||
              e === "md" || e === "html") &&
        b.size > 0 && b.size <= MAX_BYTES &&
        !/\.min\.|(^|\/)(node_modules|vendor|dist|build)\//.test(b.path) &&
        !/(^|\/)(package-lock\.json|yarn\.lock|pnpm-lock\.yaml)$/.test(b.path);
    });
    // Code first, then shallow paths: the Board inspects the front of the
    // house most carefully.
    cands.sort(function (a, b) {
      var ca = CODE_EXTS.indexOf(ext(a.path)) !== -1 ? 0 : 1;
      var cb = CODE_EXTS.indexOf(ext(b.path)) !== -1 ? 0 : 1;
      if (ca !== cb) return ca - cb;
      var da = a.path.split("/").length, db = b.path.split("/").length;
      return da - db || (a.path < b.path ? -1 : 1);
    });
    // The Board always reads the yard signs on the front lawn.
    var readme = cands.filter(function (b) { return /^readme/i.test(b.path); });
    var rest = cands.filter(function (b) { return readme.indexOf(b) === -1; });
    return { sample: readme.slice(0, 1).concat(rest).slice(0, SAMPLE), eligible: cands.length };
  }

  /* ------------------------------------------------------------------
     UI
     ---------------------------------------------------------------- */
  var logEl = $("#inspect-log"), logWrap = $("#inspect-log-wrap");
  var report = $("#report"), btn = $("#inspect-btn"), input = $("#repo-url");

  function log(msg) {
    logEl.textContent += (logEl.textContent ? "\n" : "") + msg;
    logEl.scrollTop = logEl.scrollHeight;
  }
  function fail(html) {
    report.innerHTML = "<div class='report-error'>" + html + "</div>";
  }

  document.querySelectorAll("#inspect-chips .chip").forEach(function (c) {
    c.addEventListener("click", function () {
      input.value = "https://github.com/" + c.getAttribute("data-repo");
      form.requestSubmit ? form.requestSubmit() : form.dispatchEvent(new Event("submit"));
    });
  });

  var busy = false;
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    if (busy) return;
    var target = parseRepo(input.value);
    report.innerHTML = "";
    if (!target) {
      fail("<b>APPLICATION REJECTED.</b> That is not a GitHub repository URL. " +
        "The Board only has jurisdiction over <code>github.com/owner/repo</code>. " +
        "Other hosts have been referred to committee.");
      return;
    }
    busy = true;
    btn.disabled = true;
    logEl.textContent = "";
    logWrap.classList.remove("hidden");
    if (hoa.charge) hoa.charge(25, "Walk-through request fee for " + target.owner + "/" + target.repo + ".");
    run(target).catch(function (err) {
      if (err instanceof NotFound) {
        fail("<b>LOT NOT FOUND.</b> " + esc(target.owner + "/" + target.repo) +
          " doesn't exist or is private. The Board does not inspect gated communities " +
          "inside gated communities.");
      } else if (err instanceof RateLimit) {
        var when = err.reset ? new Date(err.reset * 1000).toLocaleTimeString() : "later";
        fail("<b>WALK-THROUGH QUOTA EXCEEDED.</b> GitHub limits how many inspections " +
          "one visitor can request per hour. The Board will resume at " + esc(when) +
          ". Fines continue to accrue in the meantime.");
      } else {
        fail("<b>INSPECTION ABANDONED.</b> The Board member slipped on a wet lawn. (" +
          esc(err.message || err) + ")");
      }
      log("Inspection abandoned.");
    }).then(function () {
      busy = false;
      btn.disabled = false;
    });
  });

  function run(t) {
    var now = new Date();
    var full = t.owner + "/" + t.repo;
    var meta, tree, pulls, picked;
    log("$ hoa inspect github.com/" + full);
    log("Karen is putting on her visor...");
    return api("/repos/" + t.owner + "/" + t.repo).then(function (m) {
      meta = m;
      log("Lot located. Default branch: " + m.default_branch + ". Property value: ★ " +
        m.stargazers_count.toLocaleString("en-US") + ".");
      log("Gary is walking the property line...");
      return api("/repos/" + t.owner + "/" + t.repo + "/git/trees/" +
        encodeURIComponent(m.default_branch) + "?recursive=1");
    }).then(function (tr) {
      tree = tr;
      var blobs = tr.tree.filter(function (x) { return x.type === "blob"; });
      log("Counted " + blobs.length.toLocaleString("en-US") + " structures on the lot" +
        (tr.truncated ? " (the lot is so big GitHub stopped counting)" : "") + ".");
      picked = pickSample(blobs);
      log("Checking for vehicles parked on the street...");
      return api("/repos/" + t.owner + "/" + t.repo + "/pulls?state=open&per_page=100")
        .catch(function (err) { if (err instanceof RateLimit) throw err; return []; });
    }).then(function (pr) {
      pulls = pr;
      log("Measuring grass and checking paint on " + picked.sample.length + " files...");
      return pool(picked.sample, 8, function (b) {
        return raw(t.owner, t.repo, tree.sha, b.path).then(function (text) {
          return text === null ? null : { path: b.path, text: text };
        });
      });
    }).then(function (files) {
      var inspected = files.filter(Boolean);
      log("Bev is taking minutes...");
      var all = inspectTree(tree.tree.filter(function (x) { return x.type === "blob"; })
        .map(function (x) { return x.path; }), now);
      inspected.forEach(function (f) { all = all.concat(inspectText(f.path, f.text, now)); });
      all = all.concat(inspectPulls(pulls, now));
      log("Walk-through complete. Statement prepared.");
      render(t, meta, tree, picked, inspected.length, pulls.length, all, now);
    });
  }

  var VERDICTS = [
    ["Karen Whitcombe-Pruitt, President", "I drove past this repository twice to be sure. Both times, I was disappointed."],
    ["Gary Pruitt, Vice President", "I agree with Karen."],
    ["Bev, Secretary", "Minutes of this inspection are pending approval."],
    ["Mr. Hendricks, Treasurer", "(Did not attend. Signed the fine letters anyway.)"],
    ["Chad Okonkwo-Lindqvist, Member-at-Large", "I can see this repo from my kitchen window, and I don't like it."],
    ["Karen Whitcombe-Pruitt, President", "Some of us have to live next to this codebase."]
  ];

  function render(t, meta, tree, picked, inspectedCount, pullCount, all, now) {
    var full = t.owner + "/" + t.repo;
    var base = "https://github.com/" + encodeURIComponent(t.owner) + "/" + encodeURIComponent(t.repo);
    var by = {};
    ORDER.forEach(function (a) { by[a] = { count: 0, fines: 0 }; });
    var fined = 0, complaints = 0, total = 0;
    all.forEach(function (x) {
      by[x.article].count++;
      by[x.article].fines += x.fine;
      if (x.fine > 0) { fined++; total += x.fine + LETTER_FEE; }
      if (ARTICLES[x.article].grudging) complaints++;
    });

    // Extrapolate per-file fines to files the Board didn't open.
    var fileFines = all.filter(function (x) { return ["I", "II", "IV", "VI", "VIII", "XIII", "XV", "XVI"].indexOf(x.article) !== -1 && x.fine > 0; })
      .reduce(function (s, x) { return s + x.fine + LETTER_FEE; }, 0);
    var est = total;
    if (inspectedCount > 0 && picked.eligible > inspectedCount) {
      est = total - fileFines + fileFines * (picked.eligible / inspectedCount);
    }

    var standing, stampText, ok = false;
    if (all.length === 0) { standing = "Suspiciously clean. Follow-up inspection scheduled."; stampText = "SUSPICIOUS"; }
    else if (total === 0) { standing = "Tolerated, under protest."; stampText = "TOLERATED"; ok = true; }
    else if (total < 500) { standing = "Delinquent, but the Board is feeling generous."; stampText = "WARNING"; }
    else if (total < THRESHOLD) { standing = "Seriously delinquent. Certified mail is on its way."; stampText = "DELINQUENT"; }
    else { standing = "In foreclosure. Commits suspended. Auction on the courthouse steps."; stampText = "FORECLOSURE"; }

    var rows = ORDER.filter(function (a) { return by[a].count; }).map(function (a) {
      var art = ARTICLES[a];
      return "<tr><td>Art. " + a + "</td><td>" + esc(art.title) + "</td><td class='num'>" +
        by[a].count.toLocaleString("en-US") + "</td><td class='num'>" +
        (art.grudging ? "$0 (under protest)" : money(by[a].fines)) + "</td></tr>";
    }).join("");

    // Show the most expensive notices first, at most one per article to start.
    var seen = {}, top = [];
    var lib = function (x) { return x.detail.indexOf("Book-sharing") === 0 ? 0 : 1; };
    all.slice().sort(function (a, b) { return b.fine - a.fine || lib(a) - lib(b); }).forEach(function (x) {
      if (top.length < 8 && !seen[x.article]) { seen[x.article] = 1; top.push(x); }
    });
    var notices = top.map(function (x, i) {
      var link = null;
      if (x.article === "XI") {
        link = base + "/pull/" + encodeURIComponent(x.path.replace("PR #", ""));
      } else if (x.path !== "node_modules/") {
        link = base + "/blob/" + encodeURIComponent(meta.default_branch) + "/" +
          x.path.split("/").map(encodeURIComponent).join("/") + (x.line ? "#L" + x.line : "");
      }
      var where = esc(x.path + (x.line ? ":" + x.line : ""));
      var snippet = x.snippet ? "<code>" + esc(x.snippet.trim().slice(0, 160)) +
        (x.snippet.trim().length > 160 ? "…" : "") + "</code>" : "";
      return "<li class='" + (ARTICLES[x.article].grudging ? "grudging" : "") + "'>" +
        "<b>V-" + String(i + 1).padStart(4, "0") + " &middot; Art. " + x.article + ": " +
        esc(ARTICLES[x.article].title) + "</b><br>" +
        "<span class='where'>" + (link ? "<a href='" + esc(link) + "' target='_blank' rel='noopener'>" + where + "</a>" : where) + "</span><br>" +
        esc(x.detail) + " <strong>" + (x.fine > 0 ? money(x.fine) + " + $35 letter fee" : "$0.00") + "</strong>" +
        snippet + "</li>";
    }).join("");

    var q = VERDICTS[Math.floor(Math.random() * VERDICTS.length)];
    var sampledNote = "The Board opened " + inspectedCount + " of " +
      picked.eligible.toLocaleString("en-US") + " eligible files" +
      (tree.truncated ? " (GitHub truncated the file list for this very large lot)" : "") +
      ". Root structures, dependency manifests and node_modules were checked across the whole tree. Open PRs checked: " +
      pullCount + (pullCount === 100 ? " (first 100)" : "") + ".";

    report.innerHTML =
      "<div class='report'>" +
      "<div class='stamp" + (ok ? " ok" : "") + "' id='report-stamp'>" + esc(stampText) + "</div>" +
      "<h3>STATEMENT OF VIOLATIONS</h3>" +
      "<div class='lot'>Lot: <a href='" + esc(base) + "' target='_blank' rel='noopener'>github.com/" + esc(full) + "</a>" +
      (meta.description ? "<br><em>" + esc(meta.description) + "</em>" : "") + "</div>" +
      "<div class='facts'>" +
      "<div class='fact total'><b>" + money(total) + "</b><span>Total fines + letter fees</span></div>" +
      "<div class='fact'><b>" + all.length.toLocaleString("en-US") + "</b><span>Violations cited</span></div>" +
      "<div class='fact'><b>" + complaints.toLocaleString("en-US") + "</b><span>Neighbor complaints (preempted)</span></div>" +
      "<div class='fact'><b>★ " + meta.stargazers_count.toLocaleString("en-US") + "</b><span>Property value</span></div>" +
      (est > total ? "<div class='fact'><b>" + money(est) + "</b><span>Extrapolated, if the Board opened every file</span></div>" : "") +
      "</div>" +
      "<div><strong>Standing:</strong> " + esc(standing) + "</div>" +
      (rows ? "<table><tr><th>Article</th><th>Covenant</th><th>Count</th><th>Fines</th></tr>" + rows + "</table>" :
              "<p>No violations found. That has never happened. The Board is looking into it.</p>") +
      (notices ? "<h4>Selected Notices (full set sent by certified mail)</h4><ul class='notices'>" + notices + "</ul>" : "") +
      "<div class='verdict-quote'>“" + esc(q[1]) + "”<br>&mdash; " + esc(q[0]) + "</div>" +
      "<div class='caveat'>" + esc(sampledNote) + " Inspected " + esc(now.toLocaleString()) +
      ". Time-sensitive rules (trash day, nightfall) use your local clock. This is satire; no actual owner was fined.</div>" +
      "<div class='actions'><button class='btn' type='button' id='copy-report'>Copy summary</button></div>" +
      "</div>";

    if (hoa.slam) hoa.slam($("#report-stamp"));
    $("#copy-report").addEventListener("click", function () {
      var txt = "Whispering Pines ROA inspected github.com/" + full + ": " +
        all.length + " violations, " + money(total) + " in fines. Standing: " + standing +
        " https://krisrice.github.io/hoa-harness/#inspect=" + full;
      if (navigator.clipboard) {
        navigator.clipboard.writeText(txt).then(function () {
          if (hoa.charge) hoa.charge(10, "Removing an official report from the premises. Permit issued retroactively.");
        });
      }
    });
    report.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  // Shareable links: #inspect=owner/repo runs an inspection on load.
  var deep = decodeURIComponent(location.hash || "").match(/^#inspect=(.+)$/);
  if (deep && parseRepo(deep[1])) {
    input.value = "https://github.com/" + deep[1];
    setTimeout(function () {
      form.requestSubmit ? form.requestSubmit() : form.dispatchEvent(new Event("submit"));
    }, 400);
  }

  // Exposed for testing.
  window.WPROA_INSPECT = { parseRepo: parseRepo, inspectText: inspectText,
                           signSeason: signSeason, electionDay: electionDay,
                           inspectTree: inspectTree, inspectPulls: inspectPulls };
})();
