"""Flavours: sector variants of one pipeline (lab2, 6 Nov 2026).

A flavour is a row in the table below. It changes WHO the reader is and WHICH questions a run may pick; nothing else
(stages, agents, Irys demo, review, publishing) changes. The default flavour is the broad run as it was before
flavours existed, with one addition: it now stays out of the three sectors that have a run of their own.

How a flavour reaches the prompts. The prompt files carry tokens such as {{READER_SENTENCE}}; `agents._read`
fills them from the flavour that is current in the asyncio context (`current`, set once per article task and once
around the topic pre-pass). The default flavour fills every token with today's wording, so a default run reads the
same prompts it always did plus the sector exclusions. The user-prompt lines that code builds (READER, DEMAND
SIGNALS) take the flavour explicitly.

The split between the three sectors is the regulator test, not the industry label: a question belongs to the run
whose rulebook decides the answer. A startup's own equity is "startups" from either side of the table; a venture
fund's own formation or adviser status is "financial services"; a hospital's wage-and-hour question is the default
run. A question that sits in two flavours after that test is skipped, never forced.
"""

from __future__ import annotations

import re
from contextvars import ContextVar
from dataclasses import dataclass, field

TOKEN_RE = re.compile(r"\{\{[A-Z_]+\}\}")
AMBIGUITY_RULE = (
    "If, after that test, a candidate still sits in two of these runs, skip it and choose another; never force it "
    "into this run."
)


@dataclass(frozen=True)
class Flavour:
    key: str
    label: str
    reader: str  # "a United States legal team serving ..." : the READER line, verbatim in prompts
    readers: str  # plural form for common.md ("United States legal teams ... serving ...")
    scope: str  # what belongs to this run (empty for the default)
    exclusion: str  # the sentence other runs use to stay out of this one (empty for the default)
    guardrail: str = ""  # where this run's edge with a neighbouring run is, in plain words
    demand_words: tuple[str, ...] = ()  # ranks forum questions for the DEMAND SIGNALS block
    docs_hint: str = ""  # what the synthetic demo documents usually are in this sector
    clients: tuple[str, ...] = field(default_factory=tuple)  # named for the operator's table, not used in prompts

    @property
    def default(self) -> bool:
        return self.key == DEFAULT


DEFAULT = "default"

HEALTHCARE = Flavour(
    key="healthcare",
    label="Healthcare",
    reader="a United States legal team serving the healthcare sector",
    readers="United States legal teams (in-house and law firms) serving the healthcare sector",
    clients=("hospitals and health systems", "physician groups", "telehealth and digital health companies",
             "health plans", "pharmacies", "labs", "their business associates"),
    scope=(
        "The client is a health care provider, health plan, health care clearinghouse, or a business associate of "
        "one, and the answer turns on the sector's own rulebook: HIPAA privacy, security and breach notification; "
        "Medicare and Medicaid enrollment, payment, billing and overpayment rules; the Anti-Kickback Statute, the "
        "Stark law and False Claims Act exposure; FDA and DEA rules as they reach a provider or pharmacy; and state "
        "health care licensing, corporate practice of medicine, telehealth and certificate of need law."
    ),
    exclusion=(
        "Do not choose a question when the client is a health care provider, health plan, health care clearinghouse "
        "or their business associate and the answer turns on HIPAA, Medicare or Medicaid payment rules, the "
        "Anti-Kickback Statute, Stark, False Claims Act exposure, or a state corporate practice of medicine, health "
        "care licensing or certificate of need law."
    ),
    guardrail=(
        "A question a health care client asks that any employer or company asks (wage and hour, a vendor contract "
        "with no health law in it, a lease, a general data breach with no PHI) is not this run's question unless "
        "the answer turns on one of the health care rules above."
    ),
    demand_words=("hipaa", "business associate", "baa", "phi", "breach notif", "medicare", "medicaid", "overpayment",
                  "stark", "kickback", "false claims", "qui tam", "oig", "exclusion list", "telehealth", "cpom",
                  "corporate practice", "mso", "certificate of need", "credentialing", "npi", "patient record",
                  "controlled substance", "practice sale", "medical director"),
    docs_hint="business associate agreements, notices of privacy practices, billing and compliance policies, medical "
              "director and management services agreements, breach assessment memos",
)

FINANCIAL_SERVICES = Flavour(
    key="financial-services",
    label="Financial services",
    reader="a United States legal team serving the financial services sector, including fintech and investment firms",
    readers="United States legal teams (in-house and law firms) serving the financial services sector, including "
            "fintech and investment firms",
    clients=("banks and lenders", "payments and money transmission companies", "fintechs", "broker-dealers",
             "investment advisers", "fund sponsors (venture, private equity, hedge, real estate)", "insurers"),
    scope=(
        "The client is a bank, lender, payments or money transmission company, fintech, broker-dealer, investment "
        "adviser, fund sponsor (venture, private equity, hedge, real estate) or insurer, and the answer turns on the "
        "financial regulators' rulebook: CFPB rules and federal consumer credit law (TILA, ECOA, FCRA, EFTA, "
        "UDAAP); state lending and money transmitter licensing; FinCEN's Bank Secrecy Act and money services "
        "business rules; the SEC's adviser and fund rules (Advisers Act registration and its exemptions, Form ADV, "
        "the custody and marketing rules, the Investment Company Act fund exclusions, how a fund sells its own "
        "interests to limited partners); FINRA and broker-dealer rules; and state securities regulators."
    ),
    exclusion=(
        "Do not choose a question when the client lends to, moves money for, or holds money for consumers and the "
        "answer turns on a state lending or money transmitter license, TILA, ECOA, FCRA, EFTA, UDAAP, FinCEN money "
        "services business rules or a state attorney general's consumer finance enforcement; nor when the client is "
        "a fund, a fund sponsor or an investment adviser and the answer turns on adviser registration or an "
        "exemption from it, Form ADV, the custody or marketing rule, the Investment Company Act fund exclusions, "
        "ERISA plan assets, or how a fund sells its own interests to limited partners."
    ),
    guardrail=(
        "A venture fund's own formation, adviser status, fund marketing or limited partner terms belongs here. A "
        "startup's own stock, SAFEs, convertible notes, option grants, Delaware corporate law and founder tax "
        "belongs to the startups run, even when the question comes from the investor's side of the table: never "
        "take it here."
    ),
    demand_words=("money transmitter", "msb", "mtl", "nmls", "lender", "usury", "apr", "true lender", "bank partner",
                  "sponsor bank", "bnpl", "earned wage", "cfpb", "udaap", "reg e", "reg z", "tila", "ecoa", "fcra",
                  "chargeback", "ach", "stablecoin", "kyc", "aml", "bsa", "fincen", "wallet", "form adv",
                  "exempt reporting", "ria", "investment adviser", "advisers act", "3(c)(1)", "3(c)(7)",
                  "qualified purchaser", "accredited", "lp agreement", "limited partner", "carried interest",
                  "management fee", "side letter", "capital call", "custody rule", "marketing rule", "spv",
                  "syndicate", "emerging manager", "placement agent", "plan asset", "broker-dealer", "finra"),
    docs_hint="loan and cardholder agreements, lending and bank partnership program terms, BSA/AML policies, "
              "Form ADV drafts, fund limited partnership agreements and side letters, marketing decks",
)

STARTUPS = Flavour(
    key="startups",
    label="Startups",
    reader="a United States legal team serving startups, their founders, and the investors in their financing rounds",
    readers="United States legal teams (in-house and law firms) serving startups, their founders, and the investors "
            "in their financing rounds",
    clients=("venture-backed and pre-seed companies", "their founders", "angel and venture investors negotiating a round"),
    scope=(
        "The question is about a startup's own equity and financing: issuing stock, options, SAFEs and convertible "
        "notes to founders, employees and investors; the Regulation D or Rule 701 exemption, Form D and state "
        "notice filings for that issuer; term sheets, priced rounds, pro rata and conversion mechanics; Delaware "
        "corporate law for the company and its board; and the founder and investor tax rules in sections 83(b), "
        "409A and 1202. Either side of the table may be asking: the company issuing, or the investor negotiating "
        "the round."
    ),
    exclusion=(
        "Do not choose a question when the client is a company issuing its own stock, options, SAFEs or convertible "
        "notes to founders, employees or investors and the answer turns on Delaware corporate law, a Regulation D "
        "or Rule 701 exemption for that issuer, a Form D or state notice filing for that issuer, or the tax rules "
        "in sections 83(b), 409A and 1202."
    ),
    guardrail=(
        "The fund that invests is not this run's client for its own fund-level questions (fund formation, adviser "
        "registration, marketing its fund, limited partner terms): those belong to the financial services run. "
        "The everyday questions a startup has that any company has (employment, privacy, customer contracts, "
        "leases, disputes) belong to the general run unless the answer turns on the startup's equity or financing."
    ),
    demand_words=("safe note", "cap table", "convertible note", "term sheet", "priced round", "series a", "seed round",
                  "83(b)", "409a", "qsbs", "1202", "option pool", "vesting", "cliff", "rule 701", "form d",
                  "blue sky", "reg d", "dilution", "pre-money", "valuation cap", "delaware", "c-corp", "founder",
                  "cofounder", "equity grant"),
    docs_hint="SAFEs and convertible notes, term sheets, stock purchase and option agreements, board consents, "
              "cap table summaries, Form D drafts",
)

_SECTORS = (HEALTHCARE, FINANCIAL_SERVICES, STARTUPS)

GENERAL = Flavour(
    key=DEFAULT,
    label="General (all sectors)",
    reader="a United States legal team",
    # verbatim today's common.md wording, so the default run's prompts do not change
    readers="legal teams (in-house and law firms) in the United States, the United Kingdom and India",
    scope="",
    exclusion="",
    guardrail=(
        "Sector runs exist for healthcare, financial services and startups; their questions are not for this run:\n"
        + "\n".join(f"- {s.exclusion}" for s in _SECTORS)
        + "\nA question those clients ask that any company asks (employment, privacy, contracts, leases, disputes) "
          "is still yours."
    ),
)

FLAVOURS: dict[str, Flavour] = {f.key: f for f in (GENERAL, *_SECTORS)}
KEYS = tuple(FLAVOURS)

# The flavour of the article (or pre-pass) running in this asyncio context. Each article is its own task and a
# task copies the context at creation, so one article's flavour never leaks into another's prompts.
current: ContextVar[str] = ContextVar("flavour", default=DEFAULT)


def get(key: str | None = None) -> Flavour:
    """The flavour for `key`, or the current one when `key` is None. Unknown keys raise KeyError."""
    return FLAVOURS[key if key is not None else current.get()]


def block(flavour: Flavour) -> str:
    """The FLAVOUR block for the topic pre-pass and research prompts: what this run takes and what it leaves."""
    if flavour.default:
        return flavour.guardrail
    others = [s for s in _SECTORS if s.key != flavour.key]
    return (
        f"THIS RUN IS THE {flavour.label.upper()} RUN. Every candidate must belong to it: {flavour.scope}\n"
        f"The edge of this run: {flavour.guardrail}\n"
        "The other sector runs and the general run cover everything else; stay out of them:\n"
        + "\n".join(f"- {s.exclusion}" for s in others)
        + f"\n{AMBIGUITY_RULE}"
    )


def tokens(flavour: Flavour) -> dict[str, str]:
    """Every token a prompt file may carry, with this flavour's text for it."""
    if flavour.default:
        sentence = ("The reader of every article is a United States legal team: in-house counsel or a law-firm lawyer "
                    "advising a US business.")
        audience = "in-house legal teams and law-firm lawyers in the United States"
        write_reader = "legal team"
    else:
        sentence = (f"The reader of every article is {flavour.reader}: in-house counsel or a law-firm lawyer advising "
                    "such a client.")
        audience = f"in-house legal teams and law-firm lawyers in the United States serving {_sector_phrase(flavour)}"
        write_reader = f"legal team serving {_sector_phrase(flavour)}"
    return {
        "{{READERS}}": flavour.readers,
        "{{READER_SENTENCE}}": sentence,
        "{{AUDIENCE}}": audience,
        "{{WRITE_READER}}": write_reader,
        "{{FLAVOUR_BLOCK}}": block(flavour),
    }


def _sector_phrase(flavour: Flavour) -> str:
    """'the healthcare sector' out of 'a United States legal team serving the healthcare sector'."""
    marker = " serving "
    return flavour.reader.split(marker, 1)[1] if marker in flavour.reader else flavour.reader


def fill(text: str, flavour: Flavour | None = None) -> str:
    """Replace the prompt tokens with the flavour's wording. A token nothing fills is a build error, never shipped
    to the model as a literal."""
    chosen = flavour or get()
    for token, value in tokens(chosen).items():
        text = text.replace(token, value)
    left = TOKEN_RE.findall(text)
    if left:
        raise ValueError(f"Prompt token(s) not filled: {', '.join(sorted(set(left)))}")
    return text


def reader_line(flavour: Flavour, jurisdiction: str, domestic_jurisdiction: str) -> str:
    """The READER line of the research task, for a domestic or cross-border question."""
    if jurisdiction == domestic_jurisdiction:
        return f"READER: {flavour.reader}; this is a domestic question.\n\n"
    joint = "" if flavour.default else ","  # the default wording is today's, verbatim
    return (f"READER: {flavour.reader}{joint} whose business is exposed to {jurisdiction} law because it sells, employs, "
            f"contracts, holds data or litigates there. This is a cross-border question: frame it as that reader asks "
            f"it, never as a company based in {jurisdiction} would.\n\n")


def demand_words() -> dict[str, tuple[str, ...]]:
    """Flavour key -> words that rank forum questions for it (merged into demand.AREA_WORDS)."""
    return {f.key: f.demand_words for f in _SECTORS}


def describe() -> list[dict[str, str]]:
    """For /api/status and the form's picker."""
    return [{"key": f.key, "label": f.label, "reader": f.reader} for f in FLAVOURS.values()]
