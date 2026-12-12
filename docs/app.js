/* Whispering Pines ROA: Resident Experience Enforcement Script.
   Every interaction on this page is monitored for compliance. */
(function () {
  "use strict";

  var $ = function (sel) { return document.querySelector(sel); };
  var reduced = window.matchMedia &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var store = {
    get: function (k, d) {
      try { var v = localStorage.getItem("wproa:" + k);
            return v === null ? d : JSON.parse(v); } catch (e) { return d; }
    },
    set: function (k, v) {
      try { localStorage.setItem("wproa:" + k, JSON.stringify(v)); } catch (e) {}
    }
  };
  var money = function (x) {
    return "$" + x.toLocaleString("en-US",
      { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  };

  /* ------------------------------------------------------------------
     Toasts & modal
     ---------------------------------------------------------------- */
  function toast(title, msg) {
    var box = $("#toasts");
    var t = document.createElement("div");
    t.className = "toast";
    t.innerHTML = "<b></b><span></span>";
    t.querySelector("b").textContent = title;
    t.querySelector("span").textContent = msg;
    box.appendChild(t);
    while (box.children.length > 3) box.removeChild(box.firstChild);
    setTimeout(function () { if (t.parentNode) t.parentNode.removeChild(t); }, 6500);
  }

  function modal(title, bodyHtml, actions) {
    $("#modal-title").textContent = title;
    $("#modal-body").innerHTML = bodyHtml;
    var a = $("#modal-actions");
    a.innerHTML = "";
    (actions || [{ label: "I understand", fn: null }]).forEach(function (act, i) {
      var b = document.createElement("button");
      b.type = "button";
      b.className = "btn" + (i ? " ghost" : "");
      b.textContent = act.label;
      b.addEventListener("click", function () {
        $("#modal").classList.add("hidden");
        if (act.fn) act.fn();
      });
      a.appendChild(b);
    });
    $("#modal").classList.remove("hidden");
    a.firstChild.focus();
  }

  /* ------------------------------------------------------------------
     The account (fines follow you between visits)
     ---------------------------------------------------------------- */
  var THRESHOLD = 977.55;
  var acct = {
    balance: store.get("balance", 0),
    lot: store.get("lot", 100 + Math.floor(Math.random() * 900)),
    warned: false
  };
  store.set("lot", acct.lot);
  $("#lot").textContent = acct.lot;

  function render() {
    $("#balance").textContent = money(acct.balance);
    var pct = Math.min(100, (acct.balance / THRESHOLD) * 100);
    $("#meter").style.width = pct + "%";
    var s = $("#acct-status");
    if (acct.balance >= THRESHOLD) s.textContent = "FORECLOSURE";
    else if (acct.balance > 100) s.textContent = "Delinquent";
    else if (acct.balance > 0) s.textContent = "Under review";
    else s.textContent = "Suspiciously clean";
    store.set("balance", Math.round(acct.balance * 100) / 100);
    if (acct.balance >= THRESHOLD && !acct.warned) {
      acct.warned = true;
      foreclose();
    }
  }

  function charge(amount, why) {
    acct.balance += amount;
    var box = $("#account");
    box.classList.remove("bump");
    void box.offsetWidth;
    box.classList.add("bump");
    if (why) toast("FINE ASSESSED: " + money(amount), why);
    render();
  }

  function foreclose() {
    modal(
      "NOTICE OF INTENT TO FORECLOSE ON THIS BROWSER TAB",
      "<p>Your balance of <strong>" + money(acct.balance) + "</strong> is over the " +
      "foreclosure threshold of $977.55. That is roughly what a Frisco, TX family owed when " +
      "their HOA <a href='https://www.dallasnews.com/news/2010/06/28/hoa-foreclosed-on-home-of-frisco-soldier-while-he-was-serving-in-iraq/'>" +
      "foreclosed while the homeowner was deployed in Iraq</a>.</p>" +
      "<p>The tab will be sold at auction on the courthouse steps for $3,500.</p>",
      [
        { label: "Pay in full (+$4.95 fee)", fn: function () {
            acct.balance = 4.95; acct.warned = false; render();
            toast("PAYMENT RECEIVED", "Thank you. A $4.95 convenience fee was applied for your convenience.");
          } },
        { label: "Elect a new Board", fn: function () {
            acct.balance = 0; acct.warned = false; render();
            toast("ELECTION RESULTS", "New Board elected. All fines waived. Karen won anyway. Nobody else ran.");
          } },
        { label: "I'm on active duty", fn: function () {
            toast("SERVICEMEMBERS CIVIL RELIEF ACT", "Foreclosure paused. The Board says it 'routinely checks' for this.");
          } }
      ]);
  }

  $("#account-head").addEventListener("click", function () {
    var a = $("#account");
    a.classList.toggle("min");
    $("#account-toggle").textContent = a.classList.contains("min") ? "+" : "–";
  });
  $("#pay-btn").addEventListener("click", function () {
    if (acct.balance <= 0) {
      toast("NO BALANCE DUE", "The Board finds that suspicious and has scheduled an inspection.");
      return;
    }
    modal("REMIT PAYMENT",
      "<p>Amount due: <strong>" + money(acct.balance) + "</strong></p>" +
      "<p>Accepted methods: check (payable to Karen), certified check (payable to Karen), money order (payable to Karen).</p>",
      [
        { label: "Pay " + money(acct.balance + 4.95), fn: function () {
            acct.balance = 4.95; acct.warned = false; render();
            toast("PAYMENT RECEIVED", "Your new balance is $4.95: the convenience fee for paying.");
          } },
        { label: "Appeal ($75)", fn: function () {
            charge(75, "Appeal heard in executive session. Upheld. Hearing fee assessed.");
          } }
      ]);
  });

  // Loitering: $0.25 per second while the tab is visible.
  setInterval(function () {
    if (!document.hidden) { acct.balance += 0.25; render(); }
  }, 1000);
  render();

  /* ------------------------------------------------------------------
     Ticker
     ---------------------------------------------------------------- */
  var VIOLATIONS = [
    "LOT 14: TODO LEFT AT CURB ON A TUESDAY. $50.",
    "LOT 22: README CLASSIFIED AS STORAGE. $50/WEEK.",
    "LOT 9: #FF00FF DETECTED IN STYLESHEET. $1,000.",
    "LOT 31: 112-COLUMN LINE. GRASS LAWLESSLY TALL. $25.",
    "LOT 7: node_modules PARKED IN DRIVEWAY. $200.",
    "LOT 18: UNCOMMITTED CHANGE ON STREET 47 MIN. $75.",
    "LOT 3: ASCII CAT IN COMMENT AFTER DARK. $100.",
    "LOT 40: console.log() HUNG OUT TO DRY. COMPLAINT FILED.",
    "LOT 12: FEATURE FLAG 31 FT TALL. $100.",
    "LOT 26: APPEAL DENIED. HEARING FEE $75.",
    "LOT 5: CHRISTMAS TREE EMOJI, DAY 8. $250.",
    "LOT 11: sandbox/ DIRECTORY LOOKS LIKE A SHED. $25/DAY.",
    "LOT 29: utils.py WEIGHS 55 LBS. LIMIT IS 15. $100.",
    "LOT 8: 'build: passing' BADGE OUTSIDE ELECTION SEASON. $25.",
    "LOT 16: except: pass. SHUTTERS CLOSED SINCE 2019. $50/DAY.",
    "LOT 33: CRLF WINDOWS DON'T MATCH NEIGHBORS. $100/DAY.",
    "LOT 2: .github/ GARAGE DOOR CLOSED AT 2 PM. $200.",
    "CLUBHOUSE: STILL CLOSED FOR RENOVATION (YEAR 4)."
  ];
  var tickerHtml = VIOLATIONS.map(function (v) { return "<span>" + v + "</span>"; }).join("");
  $("#ticker").innerHTML = tickerHtml + tickerHtml;

  /* ------------------------------------------------------------------
     The website's own Article II fine
     ---------------------------------------------------------------- */
  var siteStart = Date.now();
  setInterval(function () {
    // $1,000/day per color, 6 colors, billed at 60x speed because the
    // Board prefers it that way.
    var secs = (Date.now() - siteStart) / 1000;
    $("#site-fine").textContent = money(6000 + secs * (6000 / 86400) * 60);
  }, 250);

  /* ------------------------------------------------------------------
     Hero rotator
     ---------------------------------------------------------------- */
  var LINES = [
    "A coding harness governed by a homeowners association board.",
    "Your README is a Little Free Library. Little Free Libraries are storage.",
    "TODOs may only be left at the curb within 24 hours of collection day.",
    "Your pull request has entered a 45-day review period.",
    "Appeals are heard by the people who fined you. Good luck.",
    "We don't make the rules. Real HOAs did. We just automated them."
  ];
  var rot = $("#rotator");
  if (reduced) {
    rot.textContent = LINES[0];
  } else {
    var li = 0, ci = 0, del = false;
    (function type() {
      var line = LINES[li];
      if (!del) {
        ci++;
        rot.textContent = line.slice(0, ci);
        if (ci === line.length) { del = true; return setTimeout(type, 2600); }
        return setTimeout(type, 32);
      }
      ci -= 3;
      rot.textContent = line.slice(0, Math.max(0, ci));
      if (ci <= 0) { del = false; ci = 0; li = (li + 1) % LINES.length; }
      setTimeout(type, 14);
    })();
  }

  /* ------------------------------------------------------------------
     The opt-out button does not want to be clicked
     ---------------------------------------------------------------- */
  var opt = $("#optout"), dodges = 0;
  opt.addEventListener("mouseenter", function () {
    if (dodges >= 6) { opt.textContent = "Fine. Click me."; return; }
    dodges++;
    var dx = (Math.random() * 2 - 1) * 220, dy = (Math.random() * 2 - 1) * 60;
    opt.style.left = dx + "px";
    opt.style.top = dy + "px";
    opt.textContent = ["Nope", "Opt out?", "Ha", "Too slow", "Section 4.2(b)", "Almost"][dodges - 1];
  });
  opt.addEventListener("click", function () {
    modal("OPT-OUT REQUEST RECEIVED",
      "<p>Dissolving the Association requires a <strong>67% supermajority</strong> of homeowners, " +
      "a notarized petition, and the approval of the Board you are trying to dissolve.</p>" +
      "<p>Your request has been added to the agenda for the next meeting, after Open Forum, " +
      "which is after adjournment.</p>",
      [{ label: "OK", fn: function () { charge(25, "Opt-out request processing fee."); } }]);
  });

  /* ------------------------------------------------------------------
     Your personal violation notice
     ---------------------------------------------------------------- */
  $("#n-date").textContent = new Date().toLocaleDateString("en-US",
    { year: "numeric", month: "long", day: "numeric" });
  $("#n-id").textContent = "V-" + (1000 + Math.floor(Math.random() * 9000));
  $("#n-finding").textContent =
    "During a routine walk-through, your viewport measured " + window.innerWidth +
    " × " + window.innerHeight + " pixels. The approved height for front-yard " +
    "vegetation is 80 columns. Neighbors with larger monitors have not been cited at this time.";

  function onVisible(el, fn) {
    if (!("IntersectionObserver" in window)) return fn();
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { io.disconnect(); fn(); }
      });
    }, { threshold: 0.45 });
    io.observe(el);
  }
  function slam(el) {
    el.classList.remove("slam");
    void el.offsetWidth;
    el.classList.add("slam");
  }
  onVisible($("#notice-card"), function () {
    setTimeout(function () { slam($("#notice-stamp")); }, 500);
  });

  /* ------------------------------------------------------------------
     Paint your house
     ---------------------------------------------------------------- */
  var APPROVED = {
    "#d6cfc4": "Greige No. 1", "#cfc6b8": "Tasteful Oatmeal", "#bfb5a5": "Approved Taupe",
    "#e8e2d6": "Resale Beige", "#f4f1ea": "Committee White", "#a39e93": "Muted Regret Gray",
    "#5c574f": "Dignified Mulch", "#2f2c28": "Wrought Iron (Fence Use Only)",
    "#8b1e1e": "Violation Red (Board Use Only)"
  };
  var LOUD = ["#ff2e88", "#c6ff00", "#ff6b00", "#00e5ff", "#7b2cff", "#ffd400"];
  var DENIALS = [
    "Denied. This color has been reported by three neighbors, two of whom are Gary.",
    "Denied. The Board can see this from the clubhouse. The clubhouse is closed.",
    "Denied. Property values in a 2-mile radius fell 0.4% when you picked this.",
    "Denied. Have you considered Greige No. 1? It goes with everything, mostly beige.",
    "Denied. Karen fainted. Bev is taking minutes about it.",
    "Denied. This is not a color. This is a cry for help."
  ];
  var finedColors = store.get("finedColors", {});
  var sw = $("#swatches");
  Object.keys(APPROVED).concat(LOUD).forEach(function (hex) {
    var b = document.createElement("button");
    b.type = "button";
    b.className = "swatch" + (APPROVED[hex] ? " approved" : "");
    b.style.background = hex;
    b.title = APPROVED[hex] || "Unapproved. Probably fun.";
    b.setAttribute("aria-label", (APPROVED[hex] || "Unapproved color") + " " + hex);
    b.addEventListener("click", function () { paint(hex); });
    sw.appendChild(b);
  });
  $("#paint-picker").addEventListener("change", function (e) { paint(e.target.value); });

  function paint(hex) {
    hex = hex.toLowerCase();
    $("#house-wall").setAttribute("fill", hex);
    $("#paint-hex").textContent = hex;
    $("#paint-picker").value = hex;
    var stamp = $("#paint-stamp"), verdict = $("#paint-verdict");
    if (APPROVED[hex]) {
      stamp.textContent = "APPROVED*";
      stamp.classList.add("ok");
      verdict.textContent = "“" + APPROVED[hex] + "” is approved. *Condition: you must " +
        "submit a new application if the sun hits it differently.";
    } else {
      stamp.textContent = "DENIED";
      stamp.classList.remove("ok");
      verdict.textContent = DENIALS[Math.floor(Math.random() * DENIALS.length)] +
        " Fine: $1,000.00 + $35.00 letter fee.";
      if (!finedColors[hex]) {
        finedColors[hex] = true;
        store.set("finedColors", finedColors);
        charge(1035, "Article II: " + hex + " is not on the Approved Palette.");
      } else {
        toast("REPEAT OFFENSE", hex + " was already cited. The Board remembers.");
      }
    }
    slam(stamp);
  }

  /* ------------------------------------------------------------------
     Terminal walk-through
     ---------------------------------------------------------------- */
  var TERM = [
    ["p", "$ git commit -m \"fix typo\""],
    ["", "Whispering Pines Repository Owners' Association"],
    ["", "Architectural Review Committee walk-through, " + new Date().toDateString()],
    ["", ""],
    ["h", "NOTICE OF VIOLATION  [V-0001]"],
    ["", "  Article III: Front Porch Storage (Rule 9.2.5)"],
    ["", "  Location: README.md"],
    ["", "  Book-sharing structure classified as front-yard storage."],
    ["", "  Fine: $50.00 (plus management company letter fee)"],
    ["", ""],
    ["h", "NOTICE OF VIOLATION  [V-0004]"],
    ["", "  Article II: Approved Exterior Palette"],
    ["", "  Location: src/site.css:1"],
    ["", "  Exterior color #ff00ff is not on the Approved Palette."],
    ["", "  Have you considered Greige No. 1?"],
    ["", "  Fine: $1,000.00 (plus management company letter fee)"],
    ["", ""],
    ["h", "NOTICE OF VIOLATION  [V-0007]"],
    ["", "  Article XI: Street Parking"],
    ["", "  Location: src/app.py"],
    ["", "  Vehicle (uncommitted change) parked on the street for 47"],
    ["", "  minutes. The limit is 30. Vehicles belong in the garage."],
    ["", "  Fine: $75.00 (plus management company letter fee)"],
    ["", ""],
    ["", "Account balance: $1,230.00    Foreclosure threshold: $977.55"],
    ["r", "              NOTICE OF INTENT TO FORECLOSE               "],
    ["r", "COMMIT BLOCKED: property is in foreclosure."]
  ];
  function esc(s) {
    return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }
  function termLine(kind, text) {
    var cls = { p: "p", h: "p", r: "r" }[kind];
    return cls ? "<span class='" + cls + "'>" + esc(text) + "</span>" : esc(text);
  }
  var termOut = $("#term-out");
  if (reduced) {
    termOut.innerHTML = TERM.map(function (l) { return termLine(l[0], l[1]); }).join("\n");
  } else {
    onVisible(termOut, function () {
      var i = 0;
      (function next() {
        if (i >= TERM.length) return;
        termOut.innerHTML += (i ? "\n" : "") + termLine(TERM[i][0], TERM[i][1]);
        i++;
        setTimeout(next, i === 1 ? 900 : 110);
      })();
    });
  }

  /* ------------------------------------------------------------------
     The Board (same voting rules as hoa/board.py)
     ---------------------------------------------------------------- */
  var BOARD = [
    { key: "president", name: "Karen Whitcombe-Pruitt", seat: "President", face: "👩‍💼",
      rarity: "LEGENDARY", karen: true,
      stats: { Power: 99, Patience: 3, "Tape measure": 100 },
      move: "SPEAK TO THE MANAGER: asks for the manager. She is the manager. Deals 1,000 damage." },
    { key: "vice_president", name: "Gary Pruitt", seat: "Vice President", face: "👨‍🦳",
      rarity: "COMMON", stats: { Power: 40, Independence: 0, "No relation": 100 },
      move: "SECOND THE MOTION: copies Karen's vote. Has never once done anything else." },
    { key: "treasurer", name: "Mr. Hendricks", seat: "Treasurer", face: "👻",
      rarity: "MYTHIC", stats: { Attendance: 2, Signatures: 100, Transparency: 1 },
      move: "RESERVE STUDY: appears only when money is mentioned. Votes Nay. Vanishes." },
    { key: "secretary", name: "Bev", seat: "Secretary", face: "📝",
      rarity: "UNCOMMON", stats: { Minutes: 100, Approved: 0, Opinions: 0 },
      move: "PENDING APPROVAL: abstains. Still counts toward quorum somehow." },
    { key: "member_at_large", name: "Chad Okonkwo-Lindqvist", seat: "Member-at-Large", face: "🧔",
      rarity: "RARE", stats: { Power: 61, Predictability: 12, "Kitchen view": 88 },
      move: "WINDOW CHECK: votes based on whether it's visible from their kitchen." }
  ];
  $("#cards").innerHTML = BOARD.map(function (m) {
    var stats = Object.keys(m.stats).map(function (k) {
      return "<div class='stat'><span>" + k + "</span><span class='bar'><i style='width:" +
        m.stats[k] + "%'></i></span><span>" + m.stats[k] + "</span></div>";
    }).join("");
    return "<div class='card" + (m.karen ? " karen" : "") + "'>" +
      "<span class='rarity'>" + m.rarity + "</span>" +
      "<div class='portrait'>" + m.face + "</div>" +
      "<h3>" + m.name + "</h3><div class='seat'>" + m.seat + "</div>" +
      "<div class='stats'>" + stats + "</div>" +
      "<div class='move'>" + m.move + "</div></div>";
  }).join("");

  var FAVORED = ["beige", "greige", "property value", "uniform", "consistent",
                 "compliance", "fine", "committee", "rule"];
  var MONEYWORDS = ["budget", "cost", "dues", "assessment", "reserve", "money", "$"];
  function hash(str) {
    var h = 2166136261;
    for (var i = 0; i < str.length; i++) {
      h ^= str.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return h >>> 0;
  }
  function rng(seed) {
    return function () {
      seed |= 0; seed = seed + 0x6D2B79F5 | 0;
      var t = Math.imul(seed ^ seed >>> 15, 1 | seed);
      t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
  }
  var has = function (t, words) { return words.some(function (w) { return t.indexOf(w) !== -1; }); };
  function convene(text) {
    var t = text.toLowerCase();
    var r = rng(hash(text + "|" + new Date().toDateString()));
    var v = {};
    v.president = has(t, FAVORED) ? "Yea" : "Nay";
    v.vice_president = v.president;
    v.treasurer = has(t, MONEYWORDS) ? "Nay" : "Absent";
    v.secretary = "Abstain";
    v.member_at_large = r() < 0.35 ? "Absent" : (r() < 0.4 ? "Yea" : "Nay");
    var present = Object.keys(v).filter(function (k) { return v[k] !== "Absent"; });
    var yeas = present.filter(function (k) { return v[k] === "Yea"; }).length;
    var nays = present.filter(function (k) { return v[k] === "Nay"; }).length;
    var outcome, reason, stamp;
    if (present.length < 3) {
      outcome = "TABLED"; stamp = "TABLED";
      reason = "Quorum was not reached. Your request goes on next month's agenda, where quorum will also not be reached.";
    } else if (yeas > nays) {
      outcome = "APPROVED, WITH CONDITIONS"; stamp = "APPROVED*";
      reason = "Approved on the condition that it is painted Greige No. 1 and that a new application is filed if anything about it changes, including its purpose.";
    } else if (yeas === nays) {
      outcome = "REFERRED TO COMMITTEE"; stamp = "REFERRED";
      reason = "Referred to the Architectural Review Committee. It meets quarterly. Its members are the Board.";
    } else {
      outcome = "DENIED"; stamp = "DENIED";
      reason = "The Board does not have to give a reason. As a courtesy, here is one: property values.";
    }
    return { votes: v, outcome: outcome, reason: reason, stamp: stamp };
  }

  document.querySelectorAll("#chips .chip").forEach(function (c) {
    c.addEventListener("click", function () {
      $("#petition-text").value = c.textContent;
      $("#petition-text").focus();
    });
  });

  var meetingBusy = false;
  $("#petition-form").addEventListener("submit", function (e) {
    e.preventDefault();
    var text = $("#petition-text").value.trim();
    if (!text) {
      toast("INCOMPLETE APPLICATION", "Blank petitions are rejected. The $25 filing fee is non-refundable.");
      charge(25, null);
      return;
    }
    if (meetingBusy) return;
    meetingBusy = true;
    charge(25, "Architectural Change Request filing fee.");
    var res = convene(text);
    var m = $("#meeting");
    var deadline = new Date(Date.now() + 45 * 86400000).toLocaleDateString("en-US",
      { year: "numeric", month: "long", day: "numeric" });
    m.innerHTML =
      "<h3>Regular Meeting of the Board</h3>" +
      "<div><strong>Request:</strong> <span id='req'></span></div>" +
      "<div style='margin-top:.4rem'>Called to order 7:04 PM, President's garage. " +
      "Forty minutes were spent on someone's garbage can first.</div>" +
      "<ul class='rollcall' id='rollcall'></ul>" +
      "<div id='result' class='hidden'><div class='outcome'></div><div class='reason'></div>" +
      "<div style='margin-top:.6rem;font-size:.85rem'>Review period ends " + deadline +
      ". Silence does not mean approval.</div></div>" +
      "<div class='stamp' id='meeting-stamp'></div>";
    $("#req").textContent = "“" + text + "”";
    var ul = $("#rollcall");
    BOARD.forEach(function (b) {
      var li = document.createElement("li");
      var vote = res.votes[b.key];
      li.innerHTML = "<span>" + b.seat + " " + b.name + "</span><span class='vote-tag vote-" +
        vote + "'>" + vote.toUpperCase() + "</span>";
      ul.appendChild(li);
    });
    var items = ul.querySelectorAll("li"), i = 0;
    (function reveal() {
      if (i < items.length) {
        items[i].classList.add("in");
        i++;
        return setTimeout(reveal, reduced ? 0 : 550);
      }
      var r = $("#result");
      r.querySelector(".outcome").textContent = res.outcome;
      r.querySelector(".reason").textContent = res.reason;
      r.classList.remove("hidden");
      var st = $("#meeting-stamp");
      st.textContent = res.stamp;
      slam(st);
      meetingBusy = false;
    })();
  });

  /* ------------------------------------------------------------------
     "Dark mode"
     ---------------------------------------------------------------- */
  var darkBtn = $("#dark-toggle");
  darkBtn.addEventListener("click", function () {
    if (document.body.classList.contains("board-dark")) {
      document.body.classList.remove("board-dark");
      darkBtn.textContent = "☾ Dark mode";
      toast("REVERSION NOTICE", "Returning to the previous exterior requires a new application. Filed for you. $25.");
      charge(25, null);
      return;
    }
    modal("DARK MODE REQUEST RECEIVED",
      "<p>Your request for dark mode has entered the <strong>45-day review period</strong>.</p>" +
      "<p>In the meantime, the Board has approved an interim exterior: <em>Dusk Greige</em>. " +
      "It is not dark. It is darker. It is what you're getting.</p>",
      [
        { label: "Accept Dusk Greige", fn: function () {
            document.body.classList.add("board-dark");
            darkBtn.textContent = "☀ Undo (fee applies)";
          } },
        { label: "Appeal ($75)", fn: function () {
            charge(75, "Dark mode appeal heard and denied. Karen likes the light.");
          } }
      ]);
  });

  /* ------------------------------------------------------------------
     Cookie banner
     ---------------------------------------------------------------- */
  if (!store.get("cookie", false)) {
    setTimeout(function () { $("#cookie").classList.remove("hidden"); }, 3500);
  }
  document.querySelectorAll("[data-cookie]").forEach(function (b) {
    b.addEventListener("click", function () {
      $("#cookie").classList.add("hidden");
      store.set("cookie", true);
      if (b.getAttribute("data-cookie") === "appeal") {
        charge(75, "Cookie appeal heard. Upheld. You have accepted cookies.");
      } else {
        toast("COOKIES ACCEPTED", "Thank you. Your cookies will be inspected for color compliance.");
      }
    });
  });

  /* ------------------------------------------------------------------
     Surveillance
     ---------------------------------------------------------------- */
  document.addEventListener("copy", function () {
    charge(10, "Removing materials from the premises requires a permit. Permit issued retroactively.");
  });

  var originalTitle = document.title;
  document.addEventListener("visibilitychange", function () {
    if (document.hidden) {
      document.title = "👀 We noticed you left.";
    } else {
      document.title = originalTitle;
      toast("WELCOME BACK", "Your lawn grew while you were away. It has been measured.");
    }
  });

  var idle;
  function resetIdle() {
    clearTimeout(idle);
    idle = setTimeout(function () {
      toast("LOITERING DETECTED", "You have been standing still for 45 seconds. Residents are watching from behind blinds.");
    }, 45000);
  }
  ["mousemove", "keydown", "scroll", "touchstart"].forEach(function (ev) {
    window.addEventListener(ev, resetIdle, { passive: true });
  });
  resetIdle();

  /* ------------------------------------------------------------------
     Article V: holiday snow, under written notice
     ---------------------------------------------------------------- */
  var first = store.get("firstVisit", null);
  if (!first) { first = Date.now(); store.set("firstVisit", first); }
  var day = Math.floor((Date.now() - first) / 86400000);
  var month = new Date().getMonth();
  if ((month === 11 || month === 0) && !reduced) {
    setTimeout(function () {
      if (day <= 7) {
        toast("ARTICLE V: WRITTEN NOTICE",
          "Holiday decorations (snow) detected. Day " + day + " of the 7-day grace period Florida forces on us.");
        var snow = $("#snow");
        var flakes = setInterval(function () {
          var f = document.createElement("span");
          f.className = "flake";
          f.textContent = "❄";
          f.style.left = Math.random() * 100 + "vw";
          f.style.fontSize = (10 + Math.random() * 16) + "px";
          f.style.animationDuration = (6 + Math.random() * 6) + "s";
          snow.appendChild(f);
          setTimeout(function () { snow.removeChild(f); }, 12500);
        }, 450);
        setTimeout(function () { clearInterval(flakes); }, 60000);
      } else {
        toast("ARTICLE V: DECORATIONS REMOVED",
          "Your snow stayed up more than 7 days after written notice. The Board shoveled it. $250.");
      }
    }, 6000);
  }

  /* ------------------------------------------------------------------
     Konami code: emergency board meeting
     ---------------------------------------------------------------- */
  var KONAMI = ["ArrowUp", "ArrowUp", "ArrowDown", "ArrowDown", "ArrowLeft",
                "ArrowRight", "ArrowLeft", "ArrowRight", "b", "a"];
  var kpos = 0;
  document.addEventListener("keydown", function (e) {
    kpos = (e.key === KONAMI[kpos]) ? kpos + 1 : (e.key === KONAMI[0] ? 1 : 0);
    if (kpos === KONAMI.length) {
      kpos = 0;
      document.body.classList.add("emergency");
      setTimeout(function () { document.body.classList.remove("emergency"); }, 4200);
      modal("🚨 EMERGENCY BOARD MEETING 🚨",
        "<p>Someone entered a secret code. Secret codes are not in the CC&amp;Rs.</p>" +
        "<p>The Board has convened in an emergency session (Karen's kitchen) and voted 2-0, " +
        "with one abstention and two absences, to fine whoever did this.</p>",
        [{ label: "That was me", fn: function () {
            charge(500, "Unauthorized use of a cheat code in a deed-restricted community.");
          } },
         { label: "It was Gary", fn: function () {
            toast("NOTED", "Gary has been fined. Gary voted to fine himself. Gary always votes with Karen.");
          } }]);
    }
  });

  // Shared with inspect.js.
  window.WPROA = { charge: charge, toast: toast, slam: slam };
})();
