"""Legal precedent and documented community-association behavior.

Every procedure the Board follows was found out in the wild. Real HOAs
did these things first. The Board just wrote them down and automated
them.

Summaries are short paraphrases of the linked reporting. Where a story
ended well for the homeowner, the summary says so. Fairness matters,
even to the Board's lawyers.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Citation:
    key: str
    title: str
    source: str
    url: str
    summary: str
    date: str = ""

    def short(self) -> str:
        when = f", {self.date}" if self.date else ""
        return f"{self.title} ({self.source}{when})"


_ALL = [
    Citation(
        key="clauer",
        title="HOA foreclosed on home of Frisco soldier while he was "
        "serving in Iraq",
        source="The Dallas Morning News",
        date="2010-06-28",
        url="https://www.dallasnews.com/news/2010/06/28/"
        "hoa-foreclosed-on-home-of-frisco-soldier-while-he-was-"
        "serving-in-iraq/",
        summary="While Army National Guard Capt. Michael Clauer was "
        "deployed to Iraq, his Frisco, TX homeowners association "
        "foreclosed over roughly $800-$977 in unpaid dues and the house "
        "was sold at auction for about $3,500. A settlement returned "
        "the home to the family in July 2010.",
    ),
    Citation(
        key="clauer_return",
        title="Frisco soldier who lost home to foreclosure while in "
        "Iraq gets it back",
        source="The Dallas Morning News",
        date="2010-07-29",
        url="https://www.dallasnews.com/news/2010/07/29/"
        "frisco-soldier-who-lost-home-to-foreclosure-while-in-iraq-"
        "gets-it-back/",
        summary="A court-ordered settlement conference gave the house "
        "back to the Clauers. The details are under a gag order.",
    ),
    Citation(
        key="tx_209_009",
        title="Texas Property Code §209.009, Foreclosure Prohibited "
        "for Certain Debts",
        source="Texas Legislature",
        url="https://statutes.capitol.texas.gov/Docs/PR/htm/PR.209.htm",
        summary="A Texas property owners' association may not foreclose "
        "on a lien made up only of fines or of attorney's fees tied to "
        "fines. (The Board reads this as a challenge to add more kinds "
        "of fees.)",
    ),
    Citation(
        key="morris",
        title="Morris v. West Hayden Estates First Addition HOA, "
        "104 F.4th 1128 (9th Cir. 2024)",
        source="U.S. Court of Appeals for the Ninth Circuit",
        date="2024-06-17",
        url="https://cdn.ca9.uscourts.gov/datastore/opinions/2024/06/17/"
        "19-35390.pdf",
        summary="An Idaho HOA fought a homeowner's large annual "
        "Christmas display for years. A jury awarded $75,000 under the "
        "Fair Housing Act, the trial judge cut that to $4, and the Ninth "
        "Circuit ordered a new trial on the §3617 interference claim.",
    ),
    Citation(
        key="morris_2019",
        title="Judge reverses jury's decision regarding massive "
        "Christmas display in Hayden",
        source="The Spokesman-Review",
        date="2019-04-10",
        url="https://www.spokesman.com/stories/2019/apr/10/"
        "judge-reverses-jurys-decision-to-say-hoa-did-not-d/",
        summary="The trial court replaced the $75,000 jury award with "
        "$1 per claim and barred the Christmas program under the CC&Rs.",
    ),
    Citation(
        key="fl_hb1203",
        title="Florida Gov. Ron DeSantis signs bill to give homeowners "
        "relief from HOA fines (HB 1203)",
        source="WKMG ClickOrlando",
        date="2024-06-06",
        url="https://www.clickorlando.com/news/local/2024/06/06/"
        "florida-gov-ron-desantis-signs-bill-to-give-homeowners-"
        "relief-from-hoa-fines/",
        summary="Florida had to pass a law, unanimously, so HOAs would "
        "stop fining people for trash cans left out within 24 hours of "
        "collection. The law also stops fines for holiday decorations "
        "until they stay up a week past written notice, and limits bans "
        "on parking personal and work vehicles.",
    ),
    Citation(
        key="fl_hb1203_politics",
        title="Gov. DeSantis signs bill to rein in overbearing HOAs",
        source="Florida Politics",
        url="https://floridapolitics.com/archives/677553-gov-desantis-"
        "signs-bill-to-rein-in-overbearing-hoas/",
        summary="Coverage of HB 1203's limits on HOA fines, its "
        "transparency rules, and its new felony for kickbacks.",
    ),
    Citation(
        key="little_free_library",
        title="North Ridgeville HOA orders removal of Little Free "
        "Library outside a homeowner's yard",
        source="Cleveland 19 News",
        date="2026-09-18",
        url="https://www.cleveland19.com/2026/09/18/north-ridgeville-hoa-"
        "orders-removal-little-free-library-outside-homeowners-yard/",
        summary="An Ohio HOA classified a front-yard book-sharing box as "
        "'storage' under Rule 9.2.5, 'Front Porch Storage,' and "
        "threatened $50 weekly fines. The board upheld this after a "
        "hearing and offered to move the library to HOA property more "
        "than half a mile away.",
    ),
    Citation(
        key="mooresville_paint",
        title="Can the HOA make you change your house paint color?",
        source="WCNC Charlotte",
        url="https://www.wcnc.com/article/money/mooresville-home-paint-"
        "hoa-neighborhood-fine-money/275-d5d4a0b9-b787-496b-92fc-"
        "5025b637f57c",
        summary="A Mooresville, NC family was fined $1,000 for a shade "
        "of gray that wasn't on the approved list, while neighbors with "
        "other unapproved colors were left alone. A later board approved "
        "the color and waived the fines.",
    ),
    Citation(
        key="chalk_alabama",
        title="Neighbors File an HOA Complaint About Mom's 'Tacky' "
        "Chalk Art",
        source="People (via AOL)",
        url="https://www.aol.com/neighbors-file-hoa-complaint-"
        "moms-220000725.html",
        summary="An Alabama mother's driveway chalk art got an HOA notice "
        "five days after she started: wash it off by nightfall or be "
        "fined. Now she draws every morning and hoses it off every night.",
    ),
    Citation(
        key="chalk_peoria",
        title="The rules are the rules in HOA-ville, USA — even in a "
        "pandemic",
        source="Independent American Communities",
        date="2020-05-31",
        url="https://independentamericancommunities.com/2020/05/31/"
        "the-rules-are-the-rules-in-hoa-ville-usa-even-in-a-pandemic/",
        summary="In spring 2020 a Peoria, AZ HOA board had its management "
        "company send violation notices telling residents to remove "
        "children's sidewalk chalk from their driveways.",
    ),
    Citation(
        key="lawn_charlotte",
        title="HOA's fine members over lawns, landscaping",
        source="WCNC Charlotte",
        url="https://www.wcnc.com/article/news/local/hoas-fine-members-"
        "over-lawns-landscaping/275-374039783",
        summary="A dispute that began with dead grass and weeds grew into "
        "more than $9,000 in dues, attorney fees, and fines, and then an "
        "HOA foreclosure. The homeowner filed for bankruptcy the day "
        "before the courthouse-steps sale.",
    ),
    Citation(
        key="rj_driveway",
        title="HOA rules prohibit parking vehicles in driveways",
        source="Las Vegas Review-Journal (HOA advice column)",
        url="https://www.reviewjournal.com/business/business-columns/"
        "barbara-holland/hoa-rules-prohibit-parking-vehicles-in-"
        "driveways-3582737/",
        summary="An HOA advice column on community rules that ban "
        "parking in your own driveway and require vehicles to be kept in "
        "the garage, with an exception only 'to the extent that garage "
        "space is available.' (The Board's 30-minute street limit is its "
        "own embellishment. Apparently banning the driveway wasn't "
        "enough.)",
    ),
    Citation(
        key="ca_4735",
        title="California Civil Code §4735, Drought-Related "
        "Landscaping",
        source="California Legislature",
        url="https://leginfo.legislature.ca.gov/faces/codes_displaySection"
        ".xhtml?lawCode=CIV&sectionNum=4735",
        summary="California HOAs may not fine owners for cutting back or "
        "stopping lawn watering during a declared drought emergency or "
        "government water restriction.",
    ),
    Citation(
        key="flag_act",
        title="Freedom to Display the American Flag Act of 2005, "
        "Pub. L. 109-243",
        source="U.S. Congress",
        date="2006-07-24",
        url="https://www.congress.gov/bill/109th-congress/house-bill/42",
        summary="Congress had to pass a federal law so HOAs couldn't stop "
        "members from flying the U.S. flag. Associations may still set "
        "'reasonable' rules on time, place, and manner.",
    ),
    Citation(
        key="fl_720_304",
        title="Florida Statutes §720.304, Flag display; flagpoles",
        source="Florida Legislature",
        url="http://www.leg.state.fl.us/statutes/index.cfm?App_mode="
        "Display_Statute&URL=0700-0799/0720/Sections/0720.304.html",
        summary="Florida homeowners may put up one portable, removable "
        "U.S. flag and use a freestanding flagpole up to 20 feet tall, "
        "subject to reasonable association rules.",
    ),
    Citation(
        key="otard",
        title="47 CFR §1.4000, Over-the-Air Reception Devices Rule",
        source="Federal Communications Commission",
        url="https://www.fcc.gov/media/over-air-reception-devices-rule",
        summary="The FCC had to preempt HOA rules that ban or unreasonably "
        "restrict satellite dishes one meter or smaller in diameter on "
        "property the viewer controls.",
    ),
    Citation(
        key="fl_163_04",
        title="Florida Statutes §163.04, Energy devices based on "
        "renewable resources",
        source="Florida Legislature",
        url="http://www.leg.state.fl.us/statutes/index.cfm?App_mode="
        "Display_Statute&URL=0100-0199/0163/Sections/0163.04.html",
        summary="Florida's 'right to dry' law: deed restrictions may not "
        "ban clotheslines or solar collectors.",
    ),
]

CITATIONS: dict[str, Citation] = {c.key: c for c in _ALL}


def get(key: str) -> Citation:
    return CITATIONS[key]
