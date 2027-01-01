"""Official-source summaries for the wage and employment retrieval route.

These are dated reference notes, not verified determinations for a real case.
No fabricated page numbers; use the linked legislation to check actual text.
"""
from __future__ import annotations
import re
from legal_updates import record

WAGE_CODE = "https://www.indiacode.nic.in/bitstream/123456789/15793/1/aA2019-29.pdf"
IR_CODE = "https://www.indiacode.nic.in/bitstream/123456789/22040/1/a35_of_2020.pdf"
WAGE_START = "https://www.labour.gov.in/static/uploads/2025/12/0fd090d29a4576739079a7b565c8ca9d.pdf"
IR_START = "https://www.labour.gov.in/static/uploads/2025/12/3db01976470a13d7b54b0e6e410d42b8.pdf"
IR_AMENDMENT = "https://www.labour.gov.in/static/uploads/2026/02/91ef39e2096112f8b798e6c45c732e2f.pdf"
CLAIMS_PORTAL = "https://apps.labour.gov.in/state-samadhan/"

LABOUR_REFERENCES = [
    record(
        "UPDATE-LABOUR-MINIMUM-WAGE", "Code on Wages, 2019 — sections 5–8: minimum wages",
        WAGE_CODE, """Sections 5–8 prohibit paying below the applicable notified minimum
        wage and govern fixation, components and review. The rate is set by the appropriate
        government for relevant classifications; skill level, region and other prescribed
        factors can affect it. It is not one identical salary nationwide. For a specific
        minimum wage amount ask for state or central sphere, occupation/skill, wage period
        and date; consult the actual official wage notification before quoting a figure.
        Section 45 may provide the claims route for a supported minimum-wage shortfall.
        S.O. 5322(E) commenced these provisions from 21 November 2025: """ + WAGE_START,
        "Minimum wage rates and applicability; effective from 2025-11-21",
    ),
    record(
        "UPDATE-LABOUR-WAGES-17", "Code on Wages, 2019 — sections 16–17: wage payment",
        WAGE_CODE, """Monthly salary payment is ordinarily due by day seven of the next month.
        Section 16 regulates wage periods; section 17 regulates when statutory wages must be paid.
        On dismissal, removal, retrenchment, resignation or closure-related unemployment,
        payable wages are ordinarily due within two working days. Section 17(3) permits
        the appropriate government to specify another time limit in relevant circumstances,
        and section 17(4) preserves other applicable statutory payment limits.
        This is about wages within the Code, not a guarantee that every component of final
        settlement, gratuity, bonus or damages is payable on the same timetable.
        Unpaid earned wages and wrongful termination are separate issues.
        For a real claim establish the wage periods, due dates, employment status and state.
        S.O. 5322(E), 21 November 2025 brought sections 16–17 into force:
        """ + WAGE_START,
        "Payment of wages; sections 16–17; effective from 2025-11-21",
    ),
    record(
        "UPDATE-LABOUR-CLAIMS-45", "Code on Wages, 2019 — section 45: unpaid wage claims",
        WAGE_CODE, """Section 45 allows the government having jurisdiction to appoint
        claims authorities. An employee, a qualifying registered trade union or an
        Inspector-cum-Facilitator may submit a claim under the Code. A claim is ordinarily
        filed within three years after it arises; late applications may be admitted for
        sufficient cause. The authority can determine the claim and may award additional
        compensation, up to ten times the amount determined, depending on the facts.
        Compensation is discretionary, not automatic interest or a guaranteed award.
        Do not claim a separate interest entitlement or invent an oppression requirement
        under this provision. A late claim may be accepted for sufficient cause.
        If an ordered amount is unpaid, section 45(3) provides a recovery certificate
        to the district Collector or District Magistrate, with recovery as land revenue
        arrears. Do not present the Industrial Tribunal as the universal wage enforcement route.
        The competent authority and local filing arrangements depend on the appropriate
        government and establishment. Confirm jurisdiction and incident dates.
        S.O. 5322(E) brought section 45 into force on 21 November 2025:
        """ + WAGE_START,
        "Wage claims; section 45; effective from 2025-11-21",
    ),
    record(
        "UPDATE-LABOUR-IR-70", "Industrial Relations Code, 2020 — sections 2(zr), 4, 70 and 79: eligibility and process",
        IR_CODE, """Section 70 concerns retrenchment of a qualifying worker with at least
        one year of continuous service in the industry. It generally requires written
        reasons and a month's notice (or wages in lieu), retrenchment compensation
        calculated using fifteen days' average pay or the notified measure for each
        completed service year or part exceeding six months, and prescribed government
        notice. Chapter X establishments may instead face special conditions under section 79.
        These rules are not a universal rule for all employee terminations. The statutory
        definitions of worker and retrenchment, job duties, service length, nature of termination,
        contract terms, establishment size and applicable state laws matter.
        Section 2(zr) makes the actual nature of the role material: technical, operational,
        clerical and other specified work can qualify, while primarily managerial or
        administrative roles and supervisory roles over the applicable statutory/notified
        remuneration limit are excluded. Job title, salary alone or three years of service
        cannot establish eligibility. Under section 4(9)–(11), qualifying individual
        termination disputes may proceed through conciliation; a worker may apply to the
        Tribunal after 45 days have elapsed from applying to the conciliation officer,
        within two years of the termination. Check applicable transition arrangements
        and jurisdiction before suggesting the forum or timing. A wage claim is not a
        prerequisite for an independent industrial dispute.
        Dismissal for misconduct, resignation, fixed-term expiry and retrenchment are distinct;
        do not presume the case qualifies. Unpaid wages can be a separate claim irrespective
        of a retrenchment dispute. S.O. 5320(E) commenced the Code on 21 November 2025:
        """ + IR_START,
        "Eligible worker retrenchment; not every dismissal; effective from 2025-11-21",
    ),
    record(
        "UPDATE-LABOUR-IR-TRANSITION", "Industrial Relations Code (Amendment) Act, 2026 — repeal and transition",
        IR_AMENDMENT, """The 2026 amendment to section 104 of the Industrial Relations
        Code clarifies repeal of the Trade Unions Act, 1926, Industrial Employment
        (Standing Orders) Act, 1946 and Industrial Disputes Act, 1947 from the appointed
        commencement date. The amendment has deemed effect from 21 November 2025.
        Existing tribunals and statutory authorities under the repealed enactments
        continue until the corresponding Code institutions operate. The older Act or
        saved rules and proceedings may matter for older incidents or transition cases.
        Ask for date, state, sector and worker status before choosing a dispute forum.
        Do not assume all disputes must immediately go to a newly established tribunal.
        The Code on Wages is the separate source for ordinary wage payment and wage claims.""",
        "Industrial relations transition; 2026 amendment deemed effective 2025-11-21",
    ),
    record(
        "UPDATE-LABOUR-COMPLAINT", "Ministry of Labour and Employment — SAMADHAN and practical complaint preparation",
        CLAIMS_PORTAL, """SAMADHAN is a government online service for industrial disputes,
        claims and general labour complaints; its state-facing site lists participating
        jurisdictions and relevant Codes. Check whether the employer falls in the central
        or state labour sphere and use the appropriate notified authority or official
        labour department's procedure. Do not guarantee an online form exists locally,
        that the Labour Commissioner is the designated claims officer in every case,
        a hearing date, or an outcome.
        Practical evidence to gather (suggested, not a universal statutory checklist):
        employment agreement or appointment letter, pay slips, salary-credit bank statements
        with unrelated transactions redacted, attendance or work records, unpaid wage months
        and amount calculation, termination communication, relevant HR correspondence,
        and documents requested by the actual authority. Ask only for state, wage periods,
        termination date, length of service and role, not Aadhaar or full bank details in chat.
        Send a written request for owed amounts and preserve evidence; consult a labour
        advocate or legal aid if an individual dispute requires representation.""",
        "Complaint routing and evidence preparation; portal and local availability vary",
    ),
    record(
        "UPDATE-LABOUR-COMMENCEMENT", "Code on Wages, 2019 — commencement notification S.O. 5322(E)",
        WAGE_START, """The 21 November 2025 notification S.O. 5322(E) commenced specified
        provisions of the Code on Wages including sections 1–41 and 43–66.
        Section 69 addresses repeal and savings. Earlier wage laws, saved rules or orders
        can matter for prior claims. Do not confuse enactment in 2019 with operational
        commencement of these provisions. The Code on Social Security, 2020 is not the
        ordinary legal basis for demanding delayed monthly wages. Employment status,
        type of wages, state or central jurisdiction and exact accrual dates must be checked.""",
        "Code on Wages commencement; transitional application",
    ),
    record(
        "UPDATE-LABOUR-IR-COMMENCEMENT", "Industrial Relations Code, 2020 — commencement notification S.O. 5320(E)",
        IR_START, """S.O. 5320(E) appointed 21 November 2025 for commencement of the
        Industrial Relations Code, 2020. Ask when the dismissal or other event
        occurred. Read section 104 together with the 2026 amendment and any relevant
        savings or transitional provisions; do not apply a new regime simply because
        the user asks the question after the commencement date.""",
        "Industrial Relations Code commencement and incident dates",
    ),
]

# Focus on meaningful employment phrases. Do not treat ordinary "bank",
# "notice", "work", "payment" or "termination of agreement" as labour intent.
WAGE = re.compile(
    r"\b(?:wages?|salary|salaries|payroll|pay\s+slips?|minimum\s+wage|code\s+on\s+wages)\b"
    r"|జీత|వేతన|వేతనం|वेतन|तनख्वाह|मजदूरी", re.I)
EMPLOYMENT = re.compile(
    r"\b(?:employer|employees?|employment|workers?|workmen|labou?r|industrial\s+relations"
    r"|industrial\s+disputes|workplace)\b|ఉద్యోగ|కార్మిక|పనివారు|कर्मचारी|नियोक्ता|श्रम|मजदूर", re.I)
NONPAYMENT = re.compile(
    r"\b(?:unpaid|non[- ]?payment|delay(?:ed|s)?|arrears|not\s+(?:been\s+)?paid|"
    r"not\s+pay(?:ing)?|withheld|withhold(?:ing)?|outstanding|deduct(?:ion|ed|ions)?|due)\b"
    r"|చెల్లించ|బకాయి|రాలేదు|बकाया|नहीं\s+मिला|नहीं\s+दिया", re.I)
RETRAIN = re.compile(
    r"\b(?:retrenched|retrenchment|dismiss(?:al|ed)|fired|laid\s+off|layoff|termination|terminated|notice\s+period)\b"
    r"|తొలగించ|తీసివేస|ఉద్యోగం\s+పోయ|बर्खास्त|छंटनी|नौकरी\s+से\s+निकाल", re.I)
COMPLAINT = re.compile(
    r"\b(?:claim(?:s)?|complaint(?:s)?|documents?|evidence|labou?r\s+(?:court|office|commissioner)|"
    r"tribunal|samadhan|file|filing)\b|ఫిర్యాదు|పత్రాలు|शिकायत|दस्तावेज", re.I)
DATE = re.compile(r"\b(?:old|new|effective|commenc(?:ement|ed)|repeal(?:ed)?|"
                  r"previous|amend(?:ment|ed)|202[0-9]|2019)\b", re.I)
OTHER_EXPLICIT = re.compile(
    r"\b(?:domestic violence|divorce|custody|consumer protection|right to information|"
    r"criminal procedure|bns|bnss|bharatiya nyaya sanhita|property dispute|"
    r"sexual harassment|posh|personal data protection)\b", re.I)

def labour_topics(question: str) -> frozenset[str]:
    wage = bool(WAGE.search(question))
    work = bool(EMPLOYMENT.search(question))
    late = bool(NONPAYMENT.search(question))
    retrench = bool(RETRAIN.search(question))
    # A wage-law title or nonpayment of wages is independently specific.
    wage_specific = wage and (work or late or retrench or "code on wages" in question.casefold()
                              or bool(re.search(r"minimum\s+wage|వేతన|జీత|वेतन|मजदूरी", question, re.I)))
    term_specific = retrench and (work or wage or bool(re.search(
        r"\b(?:fired me|terminated me|retrenched|retrenchment)\b", question, re.I)))
    general = work and bool(re.search(r"labou?r|industrial relations|industrial disputes|employment law|"
                                     r"కార్మిక|श्रम", question, re.I))
    if not (wage_specific or term_specific or general):
        return frozenset()
    tags = set()
    if wage_specific: tags.add("wages")
    if re.search(r"minimum\s+wages?|కనీస\s+వేతన|न्यूनतम\s+वेतन|न्यूनतम\s+मजदूरी",question,re.I):
        tags.add("minimum")
    if term_specific: tags.add("termination")
    if general: tags.add("general")
    if COMPLAINT.search(question): tags.add("complaint")
    if DATE.search(question): tags.add("dates")
    return frozenset(tags)

def exclusive_labour(question: str, topics: frozenset[str], banking: bool) -> bool:
    # A narrow route is appropriate for wage/termination disputes, not a
    # generic search for all employment topics or a genuine multi-domain query.
    return bool(topics & {"wages", "termination"}) and not banking and not OTHER_EXPLICIT.search(question)

def labour_priority(topics, question):
    if not topics:
        return []
    order = []
    if "minimum" in topics:
        order += ["UPDATE-LABOUR-MINIMUM-WAGE"]
    if "wages" in topics and ("minimum" not in topics or "termination" in topics or NONPAYMENT.search(question)):
        order += ["UPDATE-LABOUR-WAGES-17"]
    if "termination" in topics:
        order += ["UPDATE-LABOUR-IR-70"]
    if "wages" in topics:
        order += ["UPDATE-LABOUR-CLAIMS-45"]
    if "termination" in topics:
        order += ["UPDATE-LABOUR-IR-TRANSITION"]
    if "complaint" in topics or topics & {"wages", "termination"}:
        order += ["UPDATE-LABOUR-COMPLAINT"]
    if "wages" in topics or "general" in topics:
        order += ["UPDATE-LABOUR-COMMENCEMENT"]
    if "termination" in topics or "general" in topics:
        order += ["UPDATE-LABOUR-IR-COMMENCEMENT"]
    if "dates" in topics:
        order = [x for x in order if "COMMENCEMENT" in x or "TRANSITION" in x] + order
    return list(dict.fromkeys(order))

def prioritise_labour(passages, question, ordinary, k, topics, strict=False):
    priorities = labour_priority(topics, question)
    known = {p.source_id:p for p in passages if not p.private and p.source_id in priorities}
    if not known:
        return ordinary[:k]   # Private indexes must not acquire public sources.
    allowed_ids = {"VKL-030", "VKL-031"}
    if "wages" in topics and "termination" not in topics:
        allowed_ids = {"VKL-030"}
    if "termination" in topics and "wages" not in topics:
        allowed_ids = {"VKL-031"}
    ordinary = [p for p in ordinary if (
        p.private or p.source_id in known or
        (not p.source_id.startswith("UPDATE-LABOUR-") and (not strict or p.source_id in allowed_ids))
    )]
    # Keep a slot for ordinary corpus evidence on generic/multi-domain questions.
    priority_limit = k if strict else min(len(priorities), max(1, k//2))
    curated = [known[x] for x in priorities if x in known][:priority_limit]
    seen = set()
    result = []
    for p in curated + ordinary:
        key = (p.source_id,p.page)
        if key in seen:
            continue
        seen.add(key)
        result.append(p)
        if len(result) >= k:
            break
    return result

LABOUR_RULES = """
EMPLOYMENT QUESTIONS ONLY:
- Treat unpaid earned wages and dismissal/retrenchment as separate legal issues.
- Use the Code on Wages for supported wage-payment and wage-claim propositions.
  Do not substitute the Code on Social Security as the ordinary wage-claim law.
- State the event-date conditions for any cited Code provision; if the dates are
  missing, explain conditionally. Older statutes or saved rules may apply.
- Never infer qualifying worker status merely from years of service or job title.
- Do not make the wage claim a prerequisite for a termination dispute; check the
  relevant conciliation process and forum, including transition provisions.
- State that a wage-claim time window can have a sufficient-cause exception; the
  wage-payment timeline is subject to statutory qualifications.
- Never call every dismissal without notice illegal. Distinguish dismissal,
  retrenchment, fixed-term expiry and resignation. Check employee/worker status,
  actual duties, service length, contract, establishment and applicable jurisdiction.
- Identify the notified claims authority when known; otherwise direct the user to
  the official state or central labour department to confirm the correct route.
- Distinguish wage recovery, industrial disputes and discretionary compensation;
  do not promise interest, compensation, reinstatement or a court order.
- Describe practical supporting documents as suggestions, not universally mandatory
  items. Do not request government ID numbers, account numbers or confidential data.
- Cite specific supporting source IDs beside each substantive statutory claim.
- Do not discuss unrelated legal categories; ask for employment state, relevant
  dates, role and service length if they matter.
"""
