# Flavour table (final wording, generated from app/pipeline/flavours.py)

Date: 2026-11-06. This is the wording the pipeline uses. `flavours/rows.md` is the research behind it (four rows; rows B and C were merged into Financial services, row D became Startups). Edit `app/pipeline/flavours.py`, never this file, and regenerate it with flavours/make_table.py.

Where each field lands:

| Field | Prompt file | Token | Stages that read it |
|---|---|---|---|
| readers | common.md line 2 | {{READERS}} | every stage (common.md is in every system prompt) |
| reader | research task READER line; topic-pre-pass {{READER_SENTENCE}}; run start line in the log | | research, pre-pass |
| audience phrase | research.md line 3 | {{AUDIENCE}} | research |
| write reader | write.md line 3 | {{WRITE_READER}} | write |
| scope + guardrail + other runs' exclusions | research.md after the audience paragraph; topic-pre-pass section 'This run's flavour' | {{FLAVOUR_BLOCK}} | research, pre-pass |
| demand words | demand.AREA_WORDS[key] | | forum signal ranking for research and pre-pass |
| key | ledger entry `flavour` (sector runs only) | | ALREADY COVERED across every flavour |

## General (all sectors) (`default`)

| Field | Value |
|---|---|
| reader | a United States legal team |
| readers (common.md) | legal teams (in-house and law firms) in the United States, the United Kingdom and India |
| audience (research.md) | in-house legal teams and law-firm lawyers in the United States |
| write reader (write.md) | legal team |
| reader sentence (pre-pass) | The reader of every article is a United States legal team: in-house counsel or a law-firm lawyer advising a US business. |
| scope | (the general run has no scope line; it is everything the three sectors are not) |
| guardrail (the edge) | Sector runs exist for healthcare, financial services and startups; their questions are not for this run:<br>- Do not choose a question when the client is a health care provider, health plan, health care clearinghouse or their business associate and the answer turns on HIPAA, Medicare or Medicaid payment rules, the Anti-Kickback Statute, Stark, False Claims Act exposure, or a state corporate practice of medicine, health care licensing or certificate of need law.<br>- Do not choose a question when the client lends to, moves money for, or holds money for consumers and the answer turns on a state lending or money transmitter license, TILA, ECOA, FCRA, EFTA, UDAAP, FinCEN money services business rules or a state attorney general's consumer finance enforcement; nor when the client is a fund, a fund sponsor or an investment adviser and the answer turns on adviser registration or an exemption from it, Form ADV, the custody or marketing rule, the Investment Company Act fund exclusions, ERISA plan assets, or how a fund sells its own interests to limited partners.<br>- Do not choose a question when the client is a company issuing its own stock, options, SAFEs or convertible notes to founders, employees or investors and the answer turns on Delaware corporate law, a Regulation D or Rule 701 exemption for that issuer, a Form D or state notice filing for that issuer, or the tax rules in sections 83(b), 409A and 1202.<br>A question those clients ask that any company asks (employment, privacy, contracts, leases, disputes) is still yours. |
| exclusion (what the other runs are told) | (none: nothing is kept out of the general run) |
| clients | (any US business) |
| demand words | (the general run keeps the existing area words) |

Flavour block as the research and pre-pass prompts receive it:

```
Sector runs exist for healthcare, financial services and startups; their questions are not for this run:
- Do not choose a question when the client is a health care provider, health plan, health care clearinghouse or their business associate and the answer turns on HIPAA, Medicare or Medicaid payment rules, the Anti-Kickback Statute, Stark, False Claims Act exposure, or a state corporate practice of medicine, health care licensing or certificate of need law.
- Do not choose a question when the client lends to, moves money for, or holds money for consumers and the answer turns on a state lending or money transmitter license, TILA, ECOA, FCRA, EFTA, UDAAP, FinCEN money services business rules or a state attorney general's consumer finance enforcement; nor when the client is a fund, a fund sponsor or an investment adviser and the answer turns on adviser registration or an exemption from it, Form ADV, the custody or marketing rule, the Investment Company Act fund exclusions, ERISA plan assets, or how a fund sells its own interests to limited partners.
- Do not choose a question when the client is a company issuing its own stock, options, SAFEs or convertible notes to founders, employees or investors and the answer turns on Delaware corporate law, a Regulation D or Rule 701 exemption for that issuer, a Form D or state notice filing for that issuer, or the tax rules in sections 83(b), 409A and 1202.
A question those clients ask that any company asks (employment, privacy, contracts, leases, disputes) is still yours.
```

## Healthcare (`healthcare`)

| Field | Value |
|---|---|
| reader | a United States legal team serving the healthcare sector |
| readers (common.md) | United States legal teams (in-house and law firms) serving the healthcare sector |
| audience (research.md) | in-house legal teams and law-firm lawyers in the United States serving the healthcare sector |
| write reader (write.md) | legal team serving the healthcare sector |
| reader sentence (pre-pass) | The reader of every article is a United States legal team serving the healthcare sector: in-house counsel or a law-firm lawyer advising such a client. |
| scope | The client is a health care provider, health plan, health care clearinghouse, or a business associate of one, and the answer turns on the sector's own rulebook: HIPAA privacy, security and breach notification; Medicare and Medicaid enrollment, payment, billing and overpayment rules; the Anti-Kickback Statute, the Stark law and False Claims Act exposure; FDA and DEA rules as they reach a provider or pharmacy; and state health care licensing, corporate practice of medicine, telehealth and certificate of need law. |
| guardrail (the edge) | A question a health care client asks that any employer or company asks (wage and hour, a vendor contract with no health law in it, a lease, a general data breach with no PHI) is not this run's question unless the answer turns on one of the health care rules above. |
| exclusion (what the other runs are told) | Do not choose a question when the client is a health care provider, health plan, health care clearinghouse or their business associate and the answer turns on HIPAA, Medicare or Medicaid payment rules, the Anti-Kickback Statute, Stark, False Claims Act exposure, or a state corporate practice of medicine, health care licensing or certificate of need law. |
| clients | hospitals and health systems, physician groups, telehealth and digital health companies, health plans, pharmacies, labs, their business associates |
| demand words | hipaa, business associate, baa, phi, breach notif, medicare, medicaid, overpayment, stark, kickback, false claims, qui tam, oig, exclusion list, telehealth, cpom, corporate practice, mso, certificate of need, credentialing, npi, patient record, controlled substance, practice sale, medical director |

Flavour block as the research and pre-pass prompts receive it:

```
THIS RUN IS THE HEALTHCARE RUN. Every candidate must belong to it: The client is a health care provider, health plan, health care clearinghouse, or a business associate of one, and the answer turns on the sector's own rulebook: HIPAA privacy, security and breach notification; Medicare and Medicaid enrollment, payment, billing and overpayment rules; the Anti-Kickback Statute, the Stark law and False Claims Act exposure; FDA and DEA rules as they reach a provider or pharmacy; and state health care licensing, corporate practice of medicine, telehealth and certificate of need law.
The edge of this run: A question a health care client asks that any employer or company asks (wage and hour, a vendor contract with no health law in it, a lease, a general data breach with no PHI) is not this run's question unless the answer turns on one of the health care rules above.
The other sector runs and the general run cover everything else; stay out of them:
- Do not choose a question when the client lends to, moves money for, or holds money for consumers and the answer turns on a state lending or money transmitter license, TILA, ECOA, FCRA, EFTA, UDAAP, FinCEN money services business rules or a state attorney general's consumer finance enforcement; nor when the client is a fund, a fund sponsor or an investment adviser and the answer turns on adviser registration or an exemption from it, Form ADV, the custody or marketing rule, the Investment Company Act fund exclusions, ERISA plan assets, or how a fund sells its own interests to limited partners.
- Do not choose a question when the client is a company issuing its own stock, options, SAFEs or convertible notes to founders, employees or investors and the answer turns on Delaware corporate law, a Regulation D or Rule 701 exemption for that issuer, a Form D or state notice filing for that issuer, or the tax rules in sections 83(b), 409A and 1202.
If, after that test, a candidate still sits in two of these runs, skip it and choose another; never force it into this run.
```

## Financial services (`financial-services`)

| Field | Value |
|---|---|
| reader | a United States legal team serving the financial services sector, including fintech and investment firms |
| readers (common.md) | United States legal teams (in-house and law firms) serving the financial services sector, including fintech and investment firms |
| audience (research.md) | in-house legal teams and law-firm lawyers in the United States serving the financial services sector, including fintech and investment firms |
| write reader (write.md) | legal team serving the financial services sector, including fintech and investment firms |
| reader sentence (pre-pass) | The reader of every article is a United States legal team serving the financial services sector, including fintech and investment firms: in-house counsel or a law-firm lawyer advising such a client. |
| scope | The client is a bank, lender, payments or money transmission company, fintech, broker-dealer, investment adviser, fund sponsor (venture, private equity, hedge, real estate) or insurer, and the answer turns on the financial regulators' rulebook: CFPB rules and federal consumer credit law (TILA, ECOA, FCRA, EFTA, UDAAP); state lending and money transmitter licensing; FinCEN's Bank Secrecy Act and money services business rules; the SEC's adviser and fund rules (Advisers Act registration and its exemptions, Form ADV, the custody and marketing rules, the Investment Company Act fund exclusions, how a fund sells its own interests to limited partners); FINRA and broker-dealer rules; and state securities regulators. |
| guardrail (the edge) | A venture fund's own formation, adviser status, fund marketing or limited partner terms belongs here. A startup's own stock, SAFEs, convertible notes, option grants, Delaware corporate law and founder tax belongs to the startups run, even when the question comes from the investor's side of the table: never take it here. |
| exclusion (what the other runs are told) | Do not choose a question when the client lends to, moves money for, or holds money for consumers and the answer turns on a state lending or money transmitter license, TILA, ECOA, FCRA, EFTA, UDAAP, FinCEN money services business rules or a state attorney general's consumer finance enforcement; nor when the client is a fund, a fund sponsor or an investment adviser and the answer turns on adviser registration or an exemption from it, Form ADV, the custody or marketing rule, the Investment Company Act fund exclusions, ERISA plan assets, or how a fund sells its own interests to limited partners. |
| clients | banks and lenders, payments and money transmission companies, fintechs, broker-dealers, investment advisers, fund sponsors (venture, private equity, hedge, real estate), insurers |
| demand words | money transmitter, msb, mtl, nmls, lender, usury, apr, true lender, bank partner, sponsor bank, bnpl, earned wage, cfpb, udaap, reg e, reg z, tila, ecoa, fcra, chargeback, ach, stablecoin, kyc, aml, bsa, fincen, wallet, form adv, exempt reporting, ria, investment adviser, advisers act, 3(c)(1), 3(c)(7), qualified purchaser, accredited, lp agreement, limited partner, carried interest, management fee, side letter, capital call, custody rule, marketing rule, spv, syndicate, emerging manager, placement agent, plan asset, broker-dealer, finra |

Flavour block as the research and pre-pass prompts receive it:

```
THIS RUN IS THE FINANCIAL SERVICES RUN. Every candidate must belong to it: The client is a bank, lender, payments or money transmission company, fintech, broker-dealer, investment adviser, fund sponsor (venture, private equity, hedge, real estate) or insurer, and the answer turns on the financial regulators' rulebook: CFPB rules and federal consumer credit law (TILA, ECOA, FCRA, EFTA, UDAAP); state lending and money transmitter licensing; FinCEN's Bank Secrecy Act and money services business rules; the SEC's adviser and fund rules (Advisers Act registration and its exemptions, Form ADV, the custody and marketing rules, the Investment Company Act fund exclusions, how a fund sells its own interests to limited partners); FINRA and broker-dealer rules; and state securities regulators.
The edge of this run: A venture fund's own formation, adviser status, fund marketing or limited partner terms belongs here. A startup's own stock, SAFEs, convertible notes, option grants, Delaware corporate law and founder tax belongs to the startups run, even when the question comes from the investor's side of the table: never take it here.
The other sector runs and the general run cover everything else; stay out of them:
- Do not choose a question when the client is a health care provider, health plan, health care clearinghouse or their business associate and the answer turns on HIPAA, Medicare or Medicaid payment rules, the Anti-Kickback Statute, Stark, False Claims Act exposure, or a state corporate practice of medicine, health care licensing or certificate of need law.
- Do not choose a question when the client is a company issuing its own stock, options, SAFEs or convertible notes to founders, employees or investors and the answer turns on Delaware corporate law, a Regulation D or Rule 701 exemption for that issuer, a Form D or state notice filing for that issuer, or the tax rules in sections 83(b), 409A and 1202.
If, after that test, a candidate still sits in two of these runs, skip it and choose another; never force it into this run.
```

## Startups (`startups`)

| Field | Value |
|---|---|
| reader | a United States legal team serving startups, their founders, and the investors in their financing rounds |
| readers (common.md) | United States legal teams (in-house and law firms) serving startups, their founders, and the investors in their financing rounds |
| audience (research.md) | in-house legal teams and law-firm lawyers in the United States serving startups, their founders, and the investors in their financing rounds |
| write reader (write.md) | legal team serving startups, their founders, and the investors in their financing rounds |
| reader sentence (pre-pass) | The reader of every article is a United States legal team serving startups, their founders, and the investors in their financing rounds: in-house counsel or a law-firm lawyer advising such a client. |
| scope | The question is about a startup's own equity and financing: issuing stock, options, SAFEs and convertible notes to founders, employees and investors; the Regulation D or Rule 701 exemption, Form D and state notice filings for that issuer; term sheets, priced rounds, pro rata and conversion mechanics; Delaware corporate law for the company and its board; and the founder and investor tax rules in sections 83(b), 409A and 1202. Either side of the table may be asking: the company issuing, or the investor negotiating the round. |
| guardrail (the edge) | The fund that invests is not this run's client for its own fund-level questions (fund formation, adviser registration, marketing its fund, limited partner terms): those belong to the financial services run. The everyday questions a startup has that any company has (employment, privacy, customer contracts, leases, disputes) belong to the general run unless the answer turns on the startup's equity or financing. |
| exclusion (what the other runs are told) | Do not choose a question when the client is a company issuing its own stock, options, SAFEs or convertible notes to founders, employees or investors and the answer turns on Delaware corporate law, a Regulation D or Rule 701 exemption for that issuer, a Form D or state notice filing for that issuer, or the tax rules in sections 83(b), 409A and 1202. |
| clients | venture-backed and pre-seed companies, their founders, angel and venture investors negotiating a round |
| demand words | safe note, cap table, convertible note, term sheet, priced round, series a, seed round, 83(b), 409a, qsbs, 1202, option pool, vesting, cliff, rule 701, form d, blue sky, reg d, dilution, pre-money, valuation cap, delaware, c-corp, founder, cofounder, equity grant |

Flavour block as the research and pre-pass prompts receive it:

```
THIS RUN IS THE STARTUPS RUN. Every candidate must belong to it: The question is about a startup's own equity and financing: issuing stock, options, SAFEs and convertible notes to founders, employees and investors; the Regulation D or Rule 701 exemption, Form D and state notice filings for that issuer; term sheets, priced rounds, pro rata and conversion mechanics; Delaware corporate law for the company and its board; and the founder and investor tax rules in sections 83(b), 409A and 1202. Either side of the table may be asking: the company issuing, or the investor negotiating the round.
The edge of this run: The fund that invests is not this run's client for its own fund-level questions (fund formation, adviser registration, marketing its fund, limited partner terms): those belong to the financial services run. The everyday questions a startup has that any company has (employment, privacy, customer contracts, leases, disputes) belong to the general run unless the answer turns on the startup's equity or financing.
The other sector runs and the general run cover everything else; stay out of them:
- Do not choose a question when the client is a health care provider, health plan, health care clearinghouse or their business associate and the answer turns on HIPAA, Medicare or Medicaid payment rules, the Anti-Kickback Statute, Stark, False Claims Act exposure, or a state corporate practice of medicine, health care licensing or certificate of need law.
- Do not choose a question when the client lends to, moves money for, or holds money for consumers and the answer turns on a state lending or money transmitter license, TILA, ECOA, FCRA, EFTA, UDAAP, FinCEN money services business rules or a state attorney general's consumer finance enforcement; nor when the client is a fund, a fund sponsor or an investment adviser and the answer turns on adviser registration or an exemption from it, Form ADV, the custody or marketing rule, the Investment Company Act fund exclusions, ERISA plan assets, or how a fund sells its own interests to limited partners.
If, after that test, a candidate still sits in two of these runs, skip it and choose another; never force it into this run.
```

