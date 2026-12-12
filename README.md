# hoa-harness

> **Whispering Pines Repository Owners' Association**
> *Protecting Property Values Since Your Last Commit*

`hoa-harness` is a satirical coding harness. Every decision about your code
goes through a homeowners association board. It inspects your repository
against a Declaration of Covenants, Conditions & Restrictions (CC&Rs), sends
formal violation notices, keeps a ledger of fines, holds board meetings on
your feature requests, and, if your balance gets too high, forecloses on
your working tree (it blocks commits).

Each "process" the Board follows was taken from something a real
homeowners association did, or from a law a legislature had to pass to stop
HOAs from doing it. Every rule links to its source. See
[CITATIONS.md](CITATIONS.md).

> **Note from the Board:** This README is itself a violation of Article III
> (Front Porch Storage). It is a Little Free Library, and Little Free
> Libraries are storage. A fine has been assessed.

## Install

```sh
pip install git+https://github.com/krisrice/hoa-harness
# or, from a clone:
pip install -e .
```

No dependencies. Python 3.9+. (Dependencies count as satellite dishes. See
Article IX.)

## Usage

```sh
hoa init                 # join the Association (creates .hoa/)
hoa covenants            # read the CC&Rs; not knowing them is no defense
hoa inspect [paths]      # Architectural Review Committee walk-through
hoa petition "Add dark mode"   # submit an Architectural Change Request
hoa minutes              # read meeting minutes (approval pending)
hoa ledger               # statement of account
hoa pay 100              # pay fines (a convenience fee applies)
hoa appeal V-0001        # appeal a violation (it will be upheld)
hoa elect                # elect a new Board (fines waived; nothing changes)
hoa citations [key]      # legal precedent for everything above
hoa hook install         # the Board now attends every commit
```

Environment variables the Board is legally required to honor:

| Variable | Effect | Because |
|---|---|---|
| `HOA_DROUGHT=1` | Suspends Article I (Lawn Height) | Cal. Civ. Code §4735 |
| `HOA_ACTIVE_DUTY=1` | Commits allowed during foreclosure | The [Clauer case](https://www.dallasnews.com/news/2010/06/28/hoa-foreclosed-on-home-of-frisco-soldier-while-he-was-serving-in-iraq/) |

## The CC&Rs

| Art. | Rule | What it means for your code | Fine | Precedent |
|---|---|---|---|---|
| I | Lawn Height | Lines over 80 columns are overgrown grass | $25/blade | [WCNC: dead grass led to foreclosure](https://www.wcnc.com/article/news/local/hoas-fine-members-over-lawns-landscaping/275-374039783); [Cal. Civ. Code §4735](https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?lawCode=CIV&sectionNum=4735) |
| II | Approved Exterior Palette | Hex colors not on the approved palette | $1,000 | [WCNC: Mooresville family fined $1,000 for an unapproved gray](https://www.wcnc.com/article/money/mooresville-home-paint-hoa-neighborhood-fine-money/275-d5d4a0b9-b787-496b-92fc-5025b637f57c) |
| III | Front Porch Storage (Rule 9.2.5) | Unpermitted files in the repo root; READMEs are Little Free Libraries | $50/week | [Cleveland 19: HOA orders Little Free Library removed as "storage"](https://www.cleveland19.com/2026/09/18/north-ridgeville-hoa-orders-removal-little-free-library-outside-homeowners-yard/) |
| IV | Chalk & Graffiti | Emoji and ASCII art in comments; wash off by nightfall | $100 after 6 PM | [People/AOL: "tacky" chalk art notice](https://www.aol.com/neighbors-file-hoa-complaint-moms-220000725.html); [IAC: Peoria HOA chalk notices](https://independentamericancommunities.com/2020/05/31/the-rules-are-the-rules-in-hoa-ville-usa-even-in-a-pandemic/) |
| V | Holiday Decorations | Festive emoji; fined only 7+ days after written notice | $250 | [*Morris v. West Hayden Estates*, 9th Cir. 2024](https://cdn.ca9.uscourts.gov/datastore/opinions/2024/06/17/19-35390.pdf); [Florida HB 1203](https://www.clickorlando.com/news/local/2024/06/06/florida-gov-ron-desantis-signs-bill-to-give-homeowners-relief-from-hoa-fines/) |
| VI | Refuse Receptacles | `TODO`/`FIXME`/`XXX`/`HACK` outside 24h of collection day (Friday) | $50 | [Florida HB 1203](https://www.clickorlando.com/news/local/2024/06/06/florida-gov-ron-desantis-signs-bill-to-give-homeowners-relief-from-hoa-fines/) |
| VII | Clotheslines | Debug `print`/`console.log`; preempted, so a complaint is filed | $0 (under protest) | [Fla. Stat. §163.04 ("right to dry")](http://www.leg.state.fl.us/statutes/index.cfm?App_mode=Display_Statute&URL=0100-0199/0163/Sections/0163.04.html) |
| VIII | Flags & Flagpoles | Feature flags are protected; flag names over 20 chars are not | $100 | [Freedom to Display the American Flag Act](https://www.congress.gov/bill/109th-congress/house-bill/42); [Fla. Stat. §720.304](http://www.leg.state.fl.us/statutes/index.cfm?App_mode=Display_Statute&URL=0700-0799/0720/Sections/0720.304.html); [WaPo: HOA vs. a Medal of Honor recipient's 21-ft flagpole](https://www.washingtonpost.com/archive/local/2009/12/10/war-hero-wins-battle-over-flagpole/ee975794-d5d4-46a3-951c-4542cc496940/) |
| IX | Satellite Dishes | Dependency manifests; federally preempted, names noted | $0 (under protest) | [FCC OTARD rule, 47 CFR §1.4000](https://www.fcc.gov/media/over-air-reception-devices-rule) |
| X | Boats & RVs | `node_modules/` (a boat) and `vendor/` (a work truck the law protects, which the Board ignores) parked in the driveway | $200 | [Florida HB 1203](https://www.clickorlando.com/news/local/2024/06/06/florida-gov-ron-desantis-signs-bill-to-give-homeowners-relief-from-hoa-fines/); [Jalopnik: Sarasota HOA says the new law doesn't apply](https://www.jalopnik.com/florida-hoa-insists-new-law-meant-to-stop-its-truck-ban-1851596763/) |
| XI | Street Parking | Uncommitted changes sitting more than 30 minutes are cars parked on the street; they belong in the garage (committed) | $75 | [Las Vegas Review-Journal: "HOA rules prohibit parking vehicles in driveways"](https://www.reviewjournal.com/business/business-columns/barbara-holland/hoa-rules-prohibit-parking-vehicles-in-driveways-3582737/); [Florida HB 1203](https://www.clickorlando.com/news/local/2024/06/06/florida-gov-ron-desantis-signs-bill-to-give-homeowners-relief-from-hoa-fines/) |
| XII | Playhouses & Sheds | Directories named `sandbox/`, `playground/`, `scratch/`, `tmp/`, `old/`, `wip/`… look like sheds, and sheds are prohibited | $25/day | [IAC: Missouri playhouse "looked like a shed"](https://independentamericancommunities.com/2017/09/17/rockhill-hoa-orders-homeowners-to-remove-childs-playhouse-from-backyard/); [IAC: Georgia slide, $25/day, HUD claim](https://independentamericancommunities.com/2016/11/14/hud-files-fair-housing-claim-against-ga-hoa-over-childrens-backyard-play-set/) |
| XIII | Pet Weight Limit | Code files over 1,500 lines (100 lines per pound, 15-lb limit) | $100 | [*San Vicente Villas HOA v. Cohen*: a 55-lb dog vs. a 15-lb limit](https://www.hoalawblog.com/yes_california_condominium_and_1/) |
| XIV | Yard Signs | README badges displayed outside the window from 90 days before an election to 10 days after | $25/sign | [Texas H.B. 873 (2005), now Election Code §259.002](https://www.legis.state.tx.us/tlodocs/79R/billtext/html/HB00873F.HTM) |
| XV | Storm Shutters | Empty exception handlers (`except: pass`, `catch (e) {}`) are shutters left closed after the storm | $50/day | [Palm Beach Post: "Shutters on idle homes stir feud"](http://www.ccfj.net/HOAFLshutterfeud.html) |
| XVI | Matching Windows | Files with Windows (CRLF) line endings don't match the neighbors' | $100/day | [WSOC: $12K in fines over mismatched windows (she won)](https://www.wsoctv.com/news/local/homeowner-facing-more-than-12000-fines-lien-sues-hoa-has-been-winning/YPU2JSGJWJBXDCQZIDFMZPDPVY/) |
| XVII | Garage Doors | Hidden root directories (`.github/`, `.vscode/`) count as closed garage doors during business hours (Mon–Fri, 9–5) | $200 | [10TV: "California HOA demands homeowners keep garages open or pay $200"](https://www.10tv.com/article/news/nation-world/california-hoa-demands-homeowners-keep-garages-open-or-pay-200/530-013964f9-b64b-4495-8256-c7977b97e6be) |

### Procedures of the Board

- **Fines are per day.** Each violation can be cited once per calendar day,
  and again the next day.
- **Letter fees.** Every fine comes with a $35 management company letter
  fee, so the lien is never "only fines." Texas
  [Property Code §209.009](https://statutes.capitol.texas.gov/Docs/PR/htm/PR.209.htm)
  bars foreclosing on fines alone. The Board read that as a suggestion.
- **Foreclosure** starts when your balance hits **$977.55**, the amount
  reportedly owed when a Frisco, TX HOA
  [foreclosed on and sold a deployed soldier's home](https://www.dallasnews.com/news/2010/06/28/hoa-foreclosed-on-home-of-frisco-soldier-while-he-was-serving-in-iraq/)
  (the family [got it back](https://www.dallasnews.com/news/2010/07/29/frisco-soldier-who-lost-home-to-foreclosure-while-in-iraq-gets-it-back/)
  in a settlement). During foreclosure, the pre-commit hook blocks commits.
- **Appeals** are heard by the same Board that issued the fine. They are
  always upheld, and a $75 hearing fee is charged. (In North Ridgeville, the
  board [upheld its decision after a hearing](https://www.cleveland19.com/2026/09/18/north-ridgeville-hoa-orders-removal-little-free-library-outside-homeowners-yard/).)
- **Elections** waive all fines, because a
  [new Mooresville board did exactly that](https://www.wcnc.com/article/money/mooresville-home-paint-hoa-neighborhood-fine-money/275-d5d4a0b9-b787-496b-92fc-5025b637f57c).
  The President is re-elected. Nobody else ran.
- **Petitions** get a roll-call vote and a 45-day review period. The
  outcome is deterministic: the same request on the same day always gets
  the same answer.

### The Board of Directors

| Seat | Member | Voting behavior |
|---|---|---|
| President | **Karen** Whitcombe-Pruitt | Yea only if the request mentions beige, uniformity, compliance, or property values. Has asked to speak to the manager. She is the manager. |
| Vice President | Gary Pruitt | Votes however Karen voted. No relation. |
| Treasurer | Mr. Hendricks | Shows up only when money is mentioned, then votes Nay. Last seen in 2019. |
| Secretary | Bev | Always abstains. Busy taking minutes. |
| Member-at-Large | Chad Okonkwo-Lindqvist | Unpredictable. Joined to fight a fine and stayed for the power. |

Quorum is 3. Bev's abstention counts toward it. Mr. Hendricks's absence
does not.

## Development

```sh
python3 -m unittest discover -s tests
```

## Report a Neighbor (on the website)

The [homepage](https://krisrice.github.io/hoa-harness/#inspect) can inspect any
public GitHub repository right in your browser. Paste a URL and the Board
lists the files with GitHub's public API, opens a sample of up to 40 of them,
and runs a JavaScript port of the Covenants (`docs/inspect.js`). Open pull
requests count as cars parked on the street (Article XI). The report can be
shared as a link: `https://krisrice.github.io/hoa-harness/#inspect=owner/repo`.
GitHub allows about 60 unauthenticated API calls per hour per visitor, and
each inspection uses 3.

## GitHub Pages

The homepage lives in [`docs/`](docs/index.html). To publish it: in the
repository's **Settings → Pages**, set **Source** to *Deploy from a branch*,
**Branch** to `main`, and **Folder** to `/docs`.

## Disclaimer

This is satire. Whispering Pines and its Board are fictional. The incidents
and laws cited are real and are summarized from the linked reporting and
statutes. Where a story ended well for the homeowner, the summary says so.
Nothing here is legal advice. If your real HOA is doing any of this, talk to
a lawyer in your state, not a pre-commit hook.

## License

MIT. See [LICENSE](LICENSE). The license file is an approved root structure.
