import re

from datetime import (
    date,
    datetime,
    timezone,
    timedelta
)


# =====================================================
# LEGAL SOURCE REVIEW DATE
# =====================================================

REVIEWED = "2026-12-26"


def ist_today():

    return datetime.now(
        timezone(
            timedelta(hours=5, minutes=30)
        )
    ).date()


# =====================================================
# LEGAL REFERENCE STRUCTURE
# =====================================================

def record(
    sid,
    title,
    url,
    text,
    scope,
    page=0
):

    return {

        "source_id": sid,

        "title": title + " (reference summary)",

        "text": text,

        "url": url,

        "page": page,

        "category": "Official-source reference summary",

        "jurisdiction": (
            "India | "
            + scope
            + " | reviewed "
            + REVIEWED
        ),

        "private": False
    }


# =====================================================
# UPDATED LEGAL KNOWLEDGE BASE
# =====================================================

BANKING_REFERENCES = [

    # -------------------------------------------------
    # CYBERCRIME REPORTING
    # -------------------------------------------------

    record(
        "UPDATE-CYBER",

        "National Cyber Crime Reporting / RBI reporting guidance",

        "https://www.rbi.org.in/Scripts/BS_ViewMasDirections.aspx?id=13543",

        """
        For financial cyber fraud, urgently notify
        the bank through its official fraud channel.

        Report the fraud using:

        National Cybercrime Helpline: 1930

        Official reporting portal:
        https://cybercrime.gov.in/

        Preserve transaction records, messages,
        call logs and complaint acknowledgments.

        Never disclose a usable OTP or password
        to the chatbot.

        Independently contact police as appropriate.

        The RBI 2026 directions identify these
        reporting channels; the new liability regime
        applies only to transactions from 2027-01-01.
        """,

        "Reporting channels; do not infer commencement"
    ),


    # -------------------------------------------------
    # RBI EXISTING CUSTOMER LIABILITY RULES
    # -------------------------------------------------

    record(
        "UPDATE-RBI-2025",

        "RBI Commercial Banks Responsible Business Conduct Directions 2025",

        "https://www.rbi.org.in/scripts/BS_ViewMasDirections.aspx?id=13140",

        """
        Paragraphs 67-75:

        Bank-caused loss gives the customer
        zero liability.

        For an external system breach where neither
        bank nor customer is at fault:

        Reporting within three working days of
        receiving the bank alert gives zero liability.

        Reporting within four to seven working days
        gives capped liability under Table 1.

        Later reporting follows the bank's
        approved policy.

        If credential sharing caused loss through
        customer negligence, pre-report loss falls
        on the customer.

        Subsequent unauthorized losses fall on
        the bank.

        The bank must establish customer liability.

        Paragraph 72 specifies provisional reversal
        within ten working days of notification.

        Provisional reversal is not a guaranteed
        final refund.

        Paragraph 73 sets a maximum 90-day
        resolution period.

        A bank may waive customer liability.

        Confirm the bank type, transaction date
        and relevant facts.

        The 2026 amendment changes the regime
        for transactions from 2027-01-01.
        """,

        "Covered commercial banks; pre-2027 regime"
    ),


    # -------------------------------------------------
    # RBI NEW AMENDMENT 2026
    # -------------------------------------------------

    record(
        "UPDATE-RBI-2026",

        "RBI Commercial Banks Responsible Business Conduct Third Amendment 2026",

        "https://www.rbi.org.in/Scripts/BS_ViewMasDirections.aspx?id=13543",

        """
        Issued: 24 June 2026.

        Clause 3(2):

        This amendment applies to electronic
        banking transactions from 1 January 2027.

        It does not apply retrospectively
        to earlier transactions.

        Paragraphs 76K-76Q:

        The bank must establish customer liability.

        Bank negligence entails zero customer
        liability.

        A qualifying external breach reported
        within five calendar days entails
        zero liability.

        Customer negligence can entail
        pre-report loss.

        Post-report unauthorized losses are
        borne by the bank.

        Resolution ceilings:

        Domestic fraudulent transactions:
        45 calendar days.

        Cross-border fraudulent transactions:
        60 calendar days.

        Paragraphs 76T-76U:

        Conditional one-time compensation exists
        for eligible gross losses up to Rs 50,000.

        Compensation is 85 percent of net loss
        or Rs 25,000, whichever is lower.

        Bank and national cybercrime reporting
        within five calendar days is required
        for this compensation mechanism.

        The mechanism covers a defined one-year
        transaction period.

        A gross loss of Rs 150,000 does not meet
        the small-value compensation threshold.

        Other remedies depend on the facts.

        Other categories of banks have
        separate directions.
        """,

        "Transactions from 2027-01-01; scheme period applies"
    ),


    # -------------------------------------------------
    # BHARATIYA NYAYA SANHITA
    # -------------------------------------------------

    record(
        "UPDATE-BNS",

        "Bharatiya Nyaya Sanhita 2023 sections 318 and 319",

        "https://www.indiacode.nic.in/bitstream/123456789/20062/1/a2023-45.pdf#page=93",

        """
        Bharatiya Nyaya Sanhita generally commenced
        on 1 July 2024.

        Section 318(4):

        Cheating involving dishonest inducement
        to deliver property or specified
        valuable-security acts.

        Section 319:

        Cheating by personation.

        These provisions may apply to recent
        impersonation scams depending on evidence.

        For earlier offences, assess IPC
        and transition provisions.

        Do not infer forgery solely from
        impersonation or OTP misuse.
        """,

        "Offence date from 2024-07-01",

        page=93
    ),


    # -------------------------------------------------
    # INFORMATION TECHNOLOGY ACT
    # -------------------------------------------------

    record(
        "UPDATE-IT",

        "Information Technology Act 2000 sections 66C and 66D",

        "https://www.indiacode.nic.in/bitstream/123456789/13116/1/it_act_2000_updated.pdf#page=24",

        """
        Section 66C:

        Fraudulent or dishonest use of another
        person's password, electronic signature
        or unique identification feature.

        Section 66D:

        Cheating by personation through a
        communication device or computer resource.

        Application depends on evidence.

        Criminal liability does not automatically
        establish an entitlement to a bank refund.
        """,

        "Relevant electronic offences",

        page=24
    ),


    # -------------------------------------------------
    # RBI INTEGRATED OMBUDSMAN SCHEME
    # -------------------------------------------------

    record(
        "UPDATE-OMBUDSMAN",

        "RBI Integrated Ombudsman Scheme 2026 FAQ",

        "https://www.rbi.org.in/Scripts/FAQView.aspx?Id=153",

        """
        The 2026 scheme applies from 1 July 2026,
        subject to transition rules.

        First complain to the regulated entity.

        If its response is unsatisfactory
        or no response arrives in 30 days or a
        longer applicable RBI/payment-network
        period, an eligible complaint can be
        submitted free of charge.

        Official website:
        https://cms.rbi.org.in/

        The 2026 filing window is 90 days from
        the later of the applicable response
        deadline or last communication.

        Prior limitation and same-dispute
        admissibility restrictions apply.

        A favorable award or refund is not guaranteed.

        Earlier complaints may fall under
        the 2021 scheme.
        """,

        "Scheme from 2026-07-01; transition rules apply"
    ),


    # -------------------------------------------------
    # DIGITAL PAYMENT AUTHENTICATION
    # -------------------------------------------------

    record(
        "UPDATE-AUTH",

        "RBI Authentication Mechanisms for Digital Payment Transactions 2025",

        "https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=12898",

        """
        Compliance is generally required from
        1 April 2026, subject to specific provisions.

        The framework allows alternative
        authentication factors.

        Do not claim that SMS OTP is universally
        mandatory for every digital payment.
        """,

        "General compliance from 2026-04-01"
    )
]


# =====================================================
# BANKING FRAUD INTENT DETECTION
# =====================================================

BANK = re.compile(

    r"\b(bank|banking|upi|atm|card|"
    r"neft|imps|rtgs)\b|"
    r"బ్యాంక్|బ్యాంకు|యూపీఐ|"
    r"बैंक|यूपीआई",

    re.I
)


FRAUD = re.compile(

    r"\b(fraud\w*|scam\w*|otp|"
    r"phishing|vishing|unauthori[sz]\w*|"
    r"liability|ombudsman)\b|"
    r"మోసం|ఓటీపీ|మోసపోయ|"
    r"धोखाधड़ी|ओटीपी|फ्रॉड",

    re.I
)


AUTH = re.compile(

    r"authentication|two.factor|2fa|"
    r"mandatory otp|otp.*mandatory",

    re.I
)


# =====================================================
# IMPROVED LEGAL RETRIEVAL
# =====================================================

def banking_intent(query):
    return bool(BANK.search(query) and (FRAUD.search(query) or AUTH.search(query)))


def prioritise_banking(
    passages,
    query,
    ordinary,
    k
):

    if not banking_intent(query):

        return ordinary

    priority = [

        "UPDATE-CYBER",
        "UPDATE-RBI-2025",
        "UPDATE-RBI-2026",
        "UPDATE-BNS",
        "UPDATE-IT",
        "UPDATE-OMBUDSMAN",
        "UPDATE-AUTH"

    ]

    if AUTH.search(query):

        priority.remove("UPDATE-AUTH")

        priority.insert(
            1,
            "UPDATE-AUTH"
        )

    known = {

        p.source_id: p

        for p in passages

        if not p.private
        and p.source_id in priority
    }

    # Prevent public/private document mixing.

    if not known:
        return ordinary

    result = []

    seen = set()

    candidates = [

        known[source_id]

        for source_id in priority

        if source_id in known

    ] + ordinary

    for passage in candidates:

        key = (
            passage.source_id,
            passage.page
        )

        if key not in seen:

            result.append(passage)

            seen.add(key)

        if len(result) >= k:

            break

    return result[:k]


# =====================================================
# LEGAL EFFECTIVE DATE VALIDATION
# =====================================================

EFFECTIVE_DATES = {
    "UPDATE-LABOUR-MINIMUM-WAGE": (date(2025, 11, 21), None),
    "UPDATE-LABOUR-WAGES-17": (date(2025, 11, 21), None),
    "UPDATE-LABOUR-CLAIMS-45": (date(2025, 11, 21), None),
    "UPDATE-LABOUR-IR-70": (date(2025, 11, 21), None),
    "UPDATE-LABOUR-IR-TRANSITION": (date(2025, 11, 21), None),
    "UPDATE-LABOUR-COMMENCEMENT": (date(2025, 11, 21), None),
    "UPDATE-LABOUR-IR-COMMENCEMENT": (date(2025, 11, 21), None),


    "UPDATE-RBI-2026": (
        date(2027, 1, 1),
        None
    ),

    "UPDATE-RBI-2025": (
        None,
        date(2027, 1, 1)
    ),

    "UPDATE-BNS": (
        date(2024, 7, 1),
        None
    ),

    "UPDATE-OMBUDSMAN": (
        date(2026, 7, 1),
        None
    ),

    "UPDATE-AUTH": (
        date(2026, 4, 1),
        None
    )
}


def date_metadata(
    source_id,
    today=None
):

    today = today or ist_today()

    if source_id not in EFFECTIVE_DATES:

        return {}

    start, end = EFFECTIVE_DATES[source_id]

    if (
        start is not None
        and today < start
    ):

        status = (
            "not yet applicable "
            "as of question date"
        )

    elif (
        end is not None
        and today >= end
    ):

        status = (
            "previous regime; may govern "
            "earlier transactions"
        )

    else:

        status = (
            "within stated date range; "
            "scope and amendments still "
            "require checking"
        )

    return {

        "reference_reviewed": REVIEWED,

        "stated_from": (
            start.isoformat()
            if start
            else None
        ),

        "stated_until_exclusive": (
            end.isoformat()
            if end
            else None
        ),

        "calendar_status": status

    }


# =====================================================
# ADVANCED LEGAL AI VALIDATION PROMPT
# =====================================================

TEMPORAL_RULES = """
MANDATORY SOURCE AND DATE CHECK:
1. Distinguish today's date from the incident, claim-accrual or transaction date and the legal commencement date.
2. If important facts or dates are missing, explain conditionally and ask for essential details.
3. Do not apply future provisions to past events unless a sourced retrospective provision specifically applies.
4. Review date and calendar status are reference metadata, not independent confirmation of current law.
5. Reference summaries are paraphrases, not verbatim statutes; use them only within their scope.
6. Cite only provided sources that support the specific claim. Do not invent sections, references,
   case law, compensation, penalties, procedures, deadlines, page numbers or outcomes.
7. A missing PDF page is null. Never claim live government verification when none occurred.
8. Answer only the current question and selected language. For a genuine follow-up, resolve its topic
   without replaying prior answers. Omit other legal topics entirely.
9. Separate legal information from general practical suggestions and uncertainty.
10. Do not delay urgent safety/reporting steps while awaiting legal clarification where appropriate.
"""

BANKING_RULES = """
BANKING / FINANCIAL FRAUD QUESTIONS ONLY:
- Prioritize prompt bank and national cybercrime reporting when supported by sources.
- Distinguish transaction, notice, and report dates and provisional credit from final refund.
- Fraudulent OTP disclosure alone neither guarantees a refund nor proves negligence.
- Do not assert SMS OTP is mandatory for all digital payments.
- Use the offence date to distinguish IPC and BNS and do not add forgery charges without supporting facts.
- Never guarantee recovery; verify the type of instrument, customer notice, and applicable regime.
"""
