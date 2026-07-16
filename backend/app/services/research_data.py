"""Curated NSW property-law research library — real case law and legislation.

Every item below was sourced and cross-verified via live web search against
multiple independent sources (AustLII, NSW Legislation, NSW Caselaw, court
publications, and named law-firm case notes) on 2026-07-15. Citations, courts,
dates, and section numbers are as reported by those sources. `source_url`
points at the primary or best available public copy for each item.

This is deliberately conservative: items were INCLUDED only where facts were
corroborated across independent sources. Several plausible-sounding cases
turned up in search but were excluded because only a single, thin reference
was found — better to under-include than risk an inaccurate citation, which
would violate the product's core "grounded, never fabricated" principle.

`topic` maps 1:1 to the `matter_type` values used on `matters` so relevance to
a firm's own matters is direct.
"""
from __future__ import annotations

RESEARCH_ITEMS: list[dict] = [
    # ── Retail / commercial leasing ────────────────────────────────────────
    {
        "title": "Retail Leases Act 1994 (NSW) — Part 7A: unconscionable conduct & NCAT jurisdiction",
        "citation": "Retail Leases Act 1994 (NSW) Part 7A",
        "item_type": "legislation",
        "court": None,
        "decided_date": None,
        "source_name": "NSW Legislation",
        "source_url": "https://legislation.nsw.gov.au/view/whole/html/inforce/current/act-1994-046",
        "topic": "commercial_lease",
        "summary": (
            "Part 7A of the Retail Leases Act gives NCAT jurisdiction over retail "
            "tenancy claims and unconscionable or misleading conduct claims between "
            "landlords and tenants, up to $750,000 for leases entered on or after "
            "1 July 2017 (previously $450,000). Claims must be brought within 3 "
            "years of the conduct or the liability arising. A party may apply to "
            "have a claim transferred to the Supreme Court, and NCAT must transfer "
            "it if the claim is better suited to that court."
        ),
        "tags": ["retail lease", "unconscionable conduct", "NCAT", "jurisdiction"],
    },
    {
        "title": "Retail Leases Act 1994 (NSW) — termination, demolition & end-of-lease notice",
        "citation": "Retail Leases Act 1994 (NSW) ss 8, 35, 36, 44",
        "item_type": "legislation",
        "court": None,
        "decided_date": None,
        "source_name": "AustLII",
        "source_url": "https://classic.austlii.edu.au/au/legis/nsw/consol_act/rla1994135/s44.html",
        "topic": "commercial_lease",
        "summary": (
            "Section 8 fixes when a retail lease is taken to be entered into for "
            "disclosure-statement purposes; s 35 allows termination without "
            "compensation where premises must be demolished (subject to notice "
            "requirements); s 36 addresses damaged premises; and s 44 requires the "
            "lessor to give notice of its intentions before the end of the lease "
            "term (renew, negotiate a new lease, or not renew). These provisions "
            "are the statutory backbone of most NSW retail lease termination and "
            "renewal disputes."
        ),
        "tags": ["retail lease", "termination", "demolition", "renewal notice"],
    },
    # ── Strata ──────────────────────────────────────────────────────────────
    {
        "title": "The Owners – Strata Plan No 74232 v Tezel [2023] NSWCA 35",
        "citation": "[2023] NSWCA 35",
        "item_type": "case",
        "court": "NSW Court of Appeal",
        "decided_date": "2023-03-06",
        "source_name": "Pobi Lawyers (case note)",
        "source_url": "https://www.pobilawyers.com.au/the-owners-strata-plan-no-74232-v-tezel-2023-nswca-35-6-march-2023/",
        "topic": "strata",
        "summary": (
            "An owner's unit suffered water ingress from 2013, forcing her to move "
            "out; she unsuccessfully tried to re-let it in 2016 and filed a claim "
            "for lost rent in 2020. NCAT dismissed the claim as time-barred under "
            "the 2-year limitation in s 106(6) of the Strata Schemes Management Act "
            "2015, holding time ran from when the owner first became aware of the "
            "loss in 2016. The Court of Appeal considered when that limitation "
            "period actually commences for continuing common-property defect "
            "losses — a key authority on limitation periods in strata defect and "
            "lost-rent claims."
        ),
        "tags": ["strata", "building defects", "limitation period", "lost rent"],
    },
    {
        "title": "Strata Schemes Management Act 2015 (NSW) — s 106: duty to maintain common property",
        "citation": "Strata Schemes Management Act 2015 (NSW) s 106",
        "item_type": "legislation",
        "court": None,
        "decided_date": None,
        "source_name": "NSW Legislation",
        "source_url": "https://legislation.nsw.gov.au/view/whole/html/inforce/current/act-2015-050",
        "topic": "strata",
        "summary": (
            "Section 106 imposes a strict statutory duty on an owners corporation "
            "to properly maintain and keep common property in a state of good and "
            "serviceable repair, including rectifying original building defects "
            "regardless of when they arise. A lot owner's claim for damages under "
            "s 106(5) for the corporation's failure to repair is subject to a "
            "limitation period under s 106(6) (extended by 2025 amendments) — the "
            "provision at the centre of most strata defect and consequential-loss "
            "disputes."
        ),
        "tags": ["strata", "common property", "maintenance duty", "defects"],
    },
    # ── Easements ────────────────────────────────────────────────────────────
    {
        "title": "Au v Berlach [2022] NSWSC 81",
        "citation": "[2022] NSWSC 81",
        "item_type": "case",
        "court": "Supreme Court of NSW",
        "decided_date": "2022-02-04",
        "source_name": "Whiteacre (case summary)",
        "source_url": "https://www.whiteacre.com.au/substantial-interference-with-easements",
        "topic": "easement",
        "summary": (
            "Kunc J considered a dispute in which the servient (burdened) "
            "landowner refused to recognise a neighbour's right to use a "
            "registered right of way connecting the dominant land to the main "
            "road, and interfered with its use. The case is cited as an "
            "illustration of when a servient owner's conduct crosses from mere "
            "inconvenience into a real and substantial interference with an "
            "easement, actionable in nuisance."
        ),
        "tags": ["easement", "right of way", "interference", "nuisance"],
    },
    {
        "title": "Clough v Breen (No 4) [2023] NSWSC 1155",
        "citation": "[2023] NSWSC 1155",
        "item_type": "case",
        "court": "Supreme Court of NSW",
        "decided_date": "2023-09-22",
        "source_name": "Whiteacre (case summary)",
        "source_url": "https://www.whiteacre.com.au/substantial-interference-with-easements",
        "topic": "easement",
        "summary": (
            "A protracted dispute over a shared right of way used for both "
            "pedestrian access and service supply, involving cross-allegations of "
            "excessive use, trespass beyond the easement boundary, and obstruction "
            "or interference with use of the right of way. Illustrates how courts "
            "weigh competing uses of a single easement between dominant and "
            "servient owners where the original grant does not clearly resolve the "
            "dispute."
        ),
        "tags": ["easement", "right of way", "trespass", "obstruction"],
    },
    {
        "title": "Section 88B instruments — creation of easements on subdivision",
        "citation": "Conveyancing Act 1919 (NSW) s 88B",
        "item_type": "legislation",
        "court": None,
        "decided_date": None,
        "source_name": "NSW Land Registry Services — Registrar General's Guidelines",
        "source_url": "https://rg-guidelines.nswlrs.com.au/deposited_plans/easements_restrictions/sec88b_instrument",
        "topic": "easement",
        "summary": (
            "Section 88B allows an easement, profit à prendre, or restriction on "
            "use to be created by an instrument lodged with a deposited plan on "
            "subdivision, without needing separate agreement between the dominant "
            "and servient owners at that point (overcoming the common-law rule "
            "that an owner cannot grant an easement against themselves). This is "
            "the standard mechanism by which most modern rights of carriageway and "
            "drainage easements in NSW subdivisions are created."
        ),
        "tags": ["easement", "s88B", "subdivision", "deposited plan"],
    },
    # ── Adverse possession ───────────────────────────────────────────────────
    {
        "title": "McFarland v Gertos [2018] NSWSC 1629",
        "citation": "[2018] NSWSC 1629",
        "item_type": "case",
        "court": "Supreme Court of NSW (Equity)",
        "decided_date": "2018-10-30",
        "source_name": "NSW Caselaw (via Bell Legal)",
        "source_url": "https://belllegal.com.au/wp-content/uploads/2018/11/McFarland-v-Gertos-NSW-Caselaw.pdf",
        "topic": "adverse_possession",
        "summary": (
            "The registered owner of a house at Ashbury died in 1947 with no known "
            "will; a tenant remained until her death in 1998, after which the "
            "house sat vacant. Bill Gertos occupied it from 1998, changed the "
            "locks, renovated, let it to tenants, and paid rates and land tax for "
            "almost 20 years before applying for possessory title in 2017. "
            "Darke J dismissed the deceased owner's descendants' challenge and "
            "upheld Mr Gertos's right to be registered as owner under s 45D of the "
            "Real Property Act 1900 — the leading modern NSW authority on "
            "adverse possession of Torrens land."
        ),
        "tags": ["adverse possession", "possessory title", "s45D", "limitation"],
    },
    {
        "title": "Sidoti v Hardy [2021] NSWCA 105",
        "citation": "[2021] NSWCA 105",
        "item_type": "case",
        "court": "NSW Court of Appeal",
        "decided_date": "2021-05-26",
        "source_name": "13 Wentworth Chambers (case note)",
        "source_url": "https://acsl.net.au/wp-content/uploads/2021/05/Sidoti-v-Hardy-2021-NSWCA-105-26-May-2021.pdf",
        "topic": "adverse_possession",
        "summary": (
            "The Court of Appeal (Basten JA, Brereton JA, Simpson AJA) upheld a "
            "trial finding that possessory title had been obtained over part of a "
            "'limited folio' property — a strip historically used as a laneway — "
            "even though the full 12-year limitation period had not run against "
            "the current registered proprietors before the land converted from old "
            "system to Torrens title. A significant decision on how the Limitation "
            "Act 1969 and Real Property Act 1900 interact for adverse possession "
            "claims over limited/converted title."
        ),
        "tags": ["adverse possession", "limited title", "Torrens conversion", "limitation act"],
    },
    {
        "title": "Real Property Act 1900 (NSW) — s 45D: application for title by possession",
        "citation": "Real Property Act 1900 (NSW) s 45D",
        "item_type": "legislation",
        "court": None,
        "decided_date": None,
        "source_name": "AustLII",
        "source_url": "https://classic.austlii.edu.au/au/legis/nsw/consol_act/rpa1900178/s45d.html",
        "topic": "adverse_possession",
        "summary": (
            "Section 45D allows a person in adverse possession of Torrens land to "
            "apply to the Registrar-General to be registered as owner. To succeed, "
            "the applicant must show open, peaceful, and adverse possession "
            "continuous for at least 12 years, and the true owner's right to "
            "recover the land must not have already lapsed for other reasons. "
            "Applications require statutory declarations, a surveyor's report, and "
            "public notice allowing objections before registration proceeds."
        ),
        "tags": ["adverse possession", "s45D", "possessory application", "12 year rule"],
    },
    # ── Off-the-plan / sunset clauses ────────────────────────────────────────
    {
        "title": "Conveyancing Amendment (Sunset Clauses) Act 2015 (NSW) — vendor rescission regime",
        "citation": "Conveyancing Act 1919 (NSW) s 66ZL; Conveyancing Amendment (Sunset Clauses) Act 2015 No 62",
        "item_type": "legislation",
        "court": None,
        "decided_date": "2015-11-02",
        "source_name": "NSW Legislation",
        "source_url": "https://legislation.nsw.gov.au/view/whole/html/act-2015-062",
        "topic": "off_the_plan",
        "summary": (
            "Enacted after a wave of developers rescinding off-the-plan contracts "
            "under sunset clauses to resell into a rising Sydney market, this "
            "reform provides that a sunset clause can no longer automatically "
            "terminate an off-the-plan contract when the sunset date passes. A "
            "vendor may only rescind if every purchaser consents in writing, or the "
            "Supreme Court makes an order permitting rescission on the basis that "
            "it is just and equitable in the circumstances. The vendor must give "
            "purchasers at least 28 days' written notice explaining the proposed "
            "rescission and the reason for the delay, and ordinarily bears the "
            "purchaser's costs of any court application unless the purchaser "
            "unreasonably withheld consent."
        ),
        "tags": ["off the plan", "sunset clause", "rescission", "s66ZL"],
    },
    # ── Boundary encroachment ────────────────────────────────────────────────
    {
        "title": "Encroachment of Buildings Act 1922 (NSW) — relief available for encroaching structures",
        "citation": "Encroachment of Buildings Act 1922 (NSW) ss 3, 9",
        "item_type": "legislation",
        "court": None,
        "decided_date": None,
        "source_name": "NSW Legislation / AustLII",
        "source_url": "https://legislation.nsw.gov.au/view/whole/html/inforce/current/act-1922-023",
        "topic": "boundary_dispute",
        "summary": (
            "Under s 3(1), either the adjacent (affected) owner or the encroaching "
            "owner may apply to the Land and Environment Court for relief where a "
            "building crosses a boundary. The Court may order compensation, vest an "
            "interest in the encroached land in the encroaching owner, or order "
            "removal of the encroachment. Where the encroachment was neither "
            "intentional nor negligent, minimum compensation is the value of the "
            "land taken; in other cases compensation can run up to three times "
            "that value. The Court can also make ancillary vesting orders to give "
            "effect to its decision."
        ),
        "tags": ["boundary", "encroachment", "Land and Environment Court", "compensation"],
    },
    # ── Mortgagee possession ─────────────────────────────────────────────────
    {
        "title": "Real Property Act 1900 (NSW) — s 60: mortgagee's right to possession on default",
        "citation": "Real Property Act 1900 (NSW) s 60",
        "item_type": "legislation",
        "court": None,
        "decided_date": None,
        "source_name": "AustLII",
        "source_url": "https://classic.austlii.edu.au/au/legis/nsw/consol_act/rpa1900178/s60.html",
        "topic": "mortgage_possession",
        "summary": (
            "Section 60 gives a registered mortgagee the statutory right to enter "
            "into possession of the mortgaged land on default by the mortgagor, as "
            "if the mortgage were a conveyance of the land. In practice this is "
            "exercised through the Supreme Court's specialist Possession List: if "
            "the mortgagor does not file a defence within 28 days of the statement "
            "of claim, the mortgagee can obtain default judgment, followed by a "
            "writ of possession executed by the Sheriff after a notice to vacate."
        ),
        "tags": ["mortgage", "possession", "default", "s60", "possession list"],
    },
    {
        "title": "Perpetual Trustee Co Ltd v Smith — priority dispute on mortgagee enforcement",
        "citation": "discussed in (2022) 45(2) UNSW Law Journal 839",
        "item_type": "case",
        "court": "Supreme Court of NSW",
        "decided_date": None,
        "source_name": "UNSW Law Journal (Spagnolo & Rodrick, 'The Perpetual Trustee Co Ltd v Smith Priority Paradox')",
        "source_url": "https://www.austlii.edu.au/cgi-bin/viewdoc/au/journals/UNSWLawJl/2022/26.html",
        "topic": "mortgage_possession",
        "summary": (
            "After the mortgagor, Money for Living, defaulted, registered "
            "mortgagee Perpetual Trustee sought to exercise its power of sale. A "
            "group of retirees who had occupied properties under 'lease for life' "
            "arrangements brought class action proceedings claiming their "
            "occupancy rights and equitable vendor's liens should take priority "
            "over Perpetual's registered mortgages. Analysed academically as a "
            "'priority paradox' illustrating the tension between indefeasibility "
            "of a registered mortgage and unregistered equitable interests arising "
            "before enforcement."
        ),
        "tags": ["mortgage", "priority dispute", "indefeasibility", "power of sale"],
    },
    # ── Compulsory acquisition ───────────────────────────────────────────────
    {
        "title": "Land Acquisition (Just Terms Compensation) Act 1991 (NSW) — market value & relevant matters",
        "citation": "Land Acquisition (Just Terms Compensation) Act 1991 (NSW) ss 55, 56",
        "item_type": "legislation",
        "court": None,
        "decided_date": None,
        "source_name": "AustLII",
        "source_url": "https://classic.austlii.edu.au/au/legis/nsw/consol_act/latca1991442/s56.html",
        "topic": "compulsory_acquisition",
        "summary": (
            "Section 56 defines market value as the amount a willing-but-not-"
            "anxious seller would have accepted from a willing-but-not-anxious "
            "buyer at the date of acquisition, assessed on the land's highest and "
            "best use. Section 55 lists the matters compensation must have regard "
            "to: market value, any special value to the owner, and any increase or "
            "decrease in value of adjoining or severed land. An owner may object to "
            "the acquiring authority's compensation offer to the Land and "
            "Environment Court within 90 days of the compensation notice."
        ),
        "tags": ["compulsory acquisition", "just terms", "market value", "compensation"],
    },
    {
        "title": "Alexandria Landfill (Dial A Dump Group) v Roads and Maritime Services — WestConnex St Peters compensation claim",
        "citation": "Land and Environment Court of NSW, Class 3 (compensation)",
        "item_type": "case",
        "court": "Land and Environment Court of NSW",
        "decided_date": None,
        "source_name": "Norton Rose Fulbright (case commentary)",
        "source_url": "https://www.nortonrosefulbright.com/en/knowledge/publications/794ec4c6/landmark-compulsory-acquisition-decision-in-the-land-and-environment-court",
        "topic": "compulsory_acquisition",
        "summary": (
            "Roads and Maritime Services compulsorily acquired the Alexandria "
            "Landfill site at St Peters for the WestConnex St Peters Interchange "
            "(Stage 3). Companies in the Dial A Dump Group claimed compensation of "
            "roughly $583 million — reportedly the largest compensation claim in "
            "NSW compulsory acquisition history. The Land and Environment Court "
            "assessed market value at approximately $45.7 million for one lot and "
            "$3.9 million for another, far below the claim, in a decision "
            "described as landmark for how highest-and-best-use and contamination "
            "are weighed in market value assessments. Directly on point for any "
            "matter arising from acquisitions along the WestConnex corridor."
        ),
        "tags": ["compulsory acquisition", "WestConnex", "market value", "Land and Environment Court"],
    },
]
