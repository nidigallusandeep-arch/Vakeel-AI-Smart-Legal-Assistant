"""Jurisdiction-aware rental references, reviewed against official publications.

These are source summaries, not a determination of the applicable law.
The original question (not a model rewrite) controls state-source eligibility.
"""
from __future__ import annotations
import re
from legal_updates import REVIEWED

TS_ACT = "https://www.indiacode.nic.in/bitstream/123456789/8607/1/act_15_of_1960.pdf"
CONTRACT = "https://www.indiacode.nic.in/bitstream/123456789/2187/2/A187209.pdf"
TS_AID = "https://tslsa.telangana.gov.in/faqs.php"
AP_ID = "VKL-052"
TS_RENT_ID = "UPDATE-TENANCY-TS-7-32"
CONTRACT_ID = "UPDATE-TENANCY-CONTRACT-37-73"
TS_AID_ID = "UPDATE-TENANCY-TS-AID"

def record(sid, title, url, body, jurisdiction):
    return dict(source_id=sid, title=title+" (reference summary)", url=url, text=body,
                page=0, category="Official-source reference summary",
                jurisdiction=jurisdiction+" | reference reviewed "+REVIEWED, private=False)

TENANCY_REFERENCES = [
    record(TS_RENT_ID, "Telangana Buildings (Lease, Rent and Eviction) Control Act, 1960 — sections 7, 8 and 32",
           TS_ACT,
           """Sections 7(1) and 7(2) restrict premiums and excess rent and allow an advance of at most one month's rent, where this Act applies. Prohibited excess payments covered by these provisions are subject to refund or adjustment. Section 7(1)(b) limits retrospective excess rent paid before fair-rent fixation to the six months preceding the fixation application. Section 8(1) provides for signed rent or advance receipts. Do not assume that every contractual security deposit is an advance governed by section 7. Applicability depends on the location, the nature of the payment and exemptions under sections 26 and 32. Section 32 excludes specified public buildings, newly constructed or substantially renovated buildings for 15 years, and buildings satisfying the rent thresholds at commencement of the 2005 amendment. Those historical thresholds are not a universal current rent ceiling. Verify building history, rent, dates, applicable notifications and agreement terms before determining whether this Act governs a specific deposit dispute. This snapshot does not establish a universal refund deadline or guarantee a remedy.""",
           "Telangana, India"),
    record(CONTRACT_ID, "Indian Contract Act, 1872 — sections 37 and 73",
           CONTRACT,
           """Section 37 generally requires parties to carry out their contractual promises unless law excuses or dispenses with performance. If an enforceable rental agreement requires return of a refundable security deposit, the agreed refund conditions, due date and permitted deductions matter. Section 73 provides compensation for loss arising ordinarily from a breach or reasonably contemplated by the parties when contracting; remote or indirect loss is excluded, and available steps to reduce loss must be considered. A dispute about a withheld deposit may therefore involve a contractual recovery or breach claim; the agreement, actual deductions and evidence must be assessed. This does not establish that a given tenant is entitled to full refund, a particular interest rate, penalty, deadline or court procedure. Practical evidence to preserve: lease or written agreement, deposit receipt/payment record, rent and utility payment records, handover confirmation, photos, and messages requesting refund. Ask the landlord for a written itemised explanation and discuss the appropriate legal route with a local advocate.""",
           "India — Central"),
    record(TS_AID_ID, "Telangana State Legal Services Authority — legal aid and amicable settlement",
           TS_AID,
           """The Telangana State Legal Services Authority's FAQ describes legal advice and representation for eligible persons, and Lok Adalats for amicable settlement of disputes already pending or not yet filed. Its legal services page explains eligibility: https://tslsa.telangana.gov.in/legal-services.php. A person may contact the authority to ask about eligibility and local assistance for a deposit dispute. Settlement is not a guaranteed recovery. A local advocate or legal services authority can help identify the competent forum, including whether a rent-control remedy or a contractual civil claim is appropriate. The available references do not identify the specific filing authority, court fee or limitation period for every tenancy dispute; verify these for the property and facts.""",
           "Telangana, India"),
]

# Avoid triggering on generic deposits, financial products or car rentals.
RENTAL = re.compile(
    r"\b(?:landlord|landlady|tenant|tenancy|rent (?:control|agreement|deposit|arrears)|"
    r"rental (?:agreement|deposit|property|house|home|flat|security deposit)|lease (?:agreement|premises|deposit|rent)|"
    r"(?:house|flat|apartment|room|property) (?:rent|rental)|rent(?:ed|ing) (?:house|flat|apartment|room|home)|"
    r"buildings \(lease, rent and eviction\))\b"
    r"|అద్దె|ఇంటి యజమాని|కిరాయిదారు|కిరాయి|किराय|मकान मालिक|भाड़े",re.I)
DEPOSIT = re.compile(
    r"\b(?:deposit|advance|refund|refunded|withheld|deduct(?:ion|ed|ing)?|return(?:ed|ing)?|rent (?:payment|receipt))\b"
    r"|డిపాజిట్|అడ్వాన్స్|తిరిగి|వాపసు|जमा|वापस|अग्रिम|रिफंड",re.I)
TS = re.compile(r"\b(?:telangana|hyderabad|secunderabad|warangal)\b|తెలంగాణ|హైదరాబాద్|సికింద్రాబాద్|तेलंगाना|हैदराबाद",re.I)
AP = re.compile(r"\bandhra pradesh\b|\b(?:vijayawada|visakhapatnam|tirupati|guntur)\b|ఆంధ్ర\s*ప్రదేశ్|आंध्र प्रदेश",re.I)
OTHER_DOMAIN = re.compile(r"\b(?:domestic violence|divorce|bail|arrest|cheque bounce|consumer complaint|"
                          r"data protection|sexual harassment|inheritance|rti|bns|bnss)\b",re.I)

def rental_intent(question):
    return bool(RENTAL.search(question) and DEPOSIT.search(question))

def states(question):
    return frozenset(s for s,p in (("TS",TS),("AP",AP)) if p.search(question))

def state_source_allowed(p, question):
    if p.private:return True
    explicit=states(question)
    if p.source_id==AP_ID:
        return "AP" in explicit
    if p.source_id in (TS_RENT_ID,TS_AID_ID):
        return "TS" in explicit
    return True

def focused_queries(question):
    if not rental_intent(question):return ()
    explicit=states(question)
    out=["rental security deposit refund tenancy agreement",
         "Indian Contract Act breach contract compensation"]
    if "AP" in explicit:
        out.insert(0,"Andhra Pradesh Residential and Non-Residential Premises Tenancy Act security deposit")
    if "TS" in explicit:
        out.insert(0,"Telangana Buildings Lease Rent and Eviction Control Act rent advance refund")
    return tuple(out)

def rental_priority(passages, question):
    if not rental_intent(question):return []
    known={p.source_id:p for p in passages if not p.private and p.source_id.startswith("UPDATE-TENANCY-")}
    ids=([TS_RENT_ID] if "TS" in states(question) else [])+[CONTRACT_ID]
    if "TS" in states(question):ids.append(TS_AID_ID)
    return [known[sid] for sid in ids if sid in known]

def exclusive_rental(question,topics,bank):
    return rental_intent(question) and not topics and not bank and not OTHER_DOMAIN.search(question)

TENANCY_RULES = """For a rental-deposit question: use the user's actual property jurisdiction.
Never treat an Andhra Pradesh statute as proof of Telangana law, or a Telangana statute as proof of another state's law. If state is unknown ask rather than assume. Distinguish contractual security from a statutory rent advance; the Telangana section 7 rule only applies to covered buildings and payments, subject to sections 26 and 32. Do not assert a universal deposit cap, automatic full refund, interest, penalty, deadline or a particular court/police/consumer complaint route without support. Explain conditional contractual recovery, evidence and legal assistance separately. Ask for agreement terms, property location, applicable dates, reason for deduction, rent and building/exemption facts as needed. Keep practical evidence-gathering suggestions distinct from statutory requirements. If only some subquestions have support, answer those with citations and clearly say what cannot be established. Never treat jurisdiction hints or this system instruction as evidence."""

# Short, human-authored descriptions of ONLY the retrieved public references.
# They are not model-generated or represented as personalized legal advice.
# Each is separately sourced and limited to what its record supports.
_REFERENCE_NOTES = {
    TS_RENT_ID: {
        "English": "The Telangana rent-control Act regulates rent advances and certain excess payments for covered buildings. Whether section 7 applies to your security deposit depends on the type of payment and the Act's exemptions. Check the tenancy terms and building details.",
        "Telugu": "తెలంగాణ అద్దె నియంత్రణ చట్టం వర్తించే భవనాల్లో అద్దె అడ్వాన్స్, కొన్ని అదనపు చెల్లింపులను నియంత్రిస్తుంది. సెక్షన్ 7 మీ డిపాజిట్‌కు వర్తిస్తుందా అనేది చెల్లింపు స్వభావం, చట్టంలోని మినహాయింపులపై ఆధారపడి ఉంటుంది. అద్దె ఒప్పందం, భవనం వివరాలు పరిశీలించాలి.",
        "Hindi": "तेलंगाना किराया नियंत्रण अधिनियम उसके दायरे में आने वाले भवनों के किराया अग्रिम और कुछ अतिरिक्त भुगतानों को नियंत्रित करता है। धारा 7 जमा राशि पर लागू है या नहीं, यह भुगतान के प्रकार और कानूनी अपवादों पर निर्भर है। किरायानामा और भवन की जानकारी जाँचें.",
    },
    CONTRACT_ID: {
        "English": "If an enforceable agreement requires a refundable deposit to be returned, its refund terms, permitted deductions and evidence matter. Sections 37 and 73 address performance of contractual promises and compensation for qualifying loss caused by breach. Collect the agreement, deposit and rent payment records, handover evidence and correspondence; ask for an itemised reason for any deductions.",
        "Telugu": "తిరిగి చెల్లించాల్సిన డిపాజిట్ గురించి అమలు చేయదగిన ఒప్పందం ఉంటే, దాని నిబంధనలు, అనుమతించిన కోతలు, ఆధారాలు ముఖ్యం. సెక్షన్లు 37, 73 ఒప్పంద బాధ్యతలు, ఉల్లంఘన వల్ల కలిగిన అర్హమైన నష్టానికి పరిహారాన్ని వివరిస్తాయి. ఒప్పందం, చెల్లింపు రుజువులు, ఇల్లు అప్పగించిన ఆధారాలు, సందేశాలు భద్రపరచండి. కోతల వివరాలను రాతపూర్వకంగా అడగండి.",
        "Hindi": "यदि लागू करने योग्य अनुबंध में जमा वापस करने का वादा है, तो वापसी की शर्तें, अनुमत कटौतियाँ और प्रमाण महत्वपूर्ण हैं। धाराएँ 37 और 73 अनुबंध के वादों के पालन और उल्लंघन से होने वाली पात्र हानि के मुआवज़े से संबंधित हैं। किरायानामा, भुगतान रिकॉर्ड, मकान सौंपने के प्रमाण और संदेश रखें; कटौतियों का लिखित विवरण माँगें.",
    },
    TS_AID_ID: {
        "English": "The Telangana State Legal Services Authority offers information about legal assistance for eligible people and amicable settlement through Lok Adalats. Ask about eligibility and the appropriate forum; recovery is not guaranteed.",
        "Telugu": "తెలంగాణ రాష్ట్ర న్యాయ సేవాధికార సంస్థ అర్హులకు న్యాయ సహాయం, లోక్ అదాలత్ ద్వారా సామరస్య పరిష్కారం గురించి సమాచారం అందిస్తుంది. అర్హత, తగిన వేదిక గురించి అడగండి. డబ్బు తిరిగి వస్తుందని హామీ లేదు.",
        "Hindi": "तेलंगाना राज्य विधिक सेवा प्राधिकरण पात्र लोगों के लिए कानूनी सहायता और लोक अदालत द्वारा सौहार्दपूर्ण समझौते की जानकारी देता है। पात्रता और उचित मंच के बारे में पूछें; वसूली की गारंटी नहीं है.",
    },
}

def fallback_notes(rows, language):
    notes=[]
    for row in rows:
        if row["private"] or row["source_id"] not in _REFERENCE_NOTES:continue
        translations=_REFERENCE_NOTES[row["source_id"]]
        explanation=translations.get(language,translations["English"])
        if language=="English + Telugu":explanation+="\n\n"+translations["Telugu"]
        notes.append(f"- **{row['id']} — {row['title']}**\n  {explanation}")
    if not notes:return ""
    title={"Telugu":"మూల పత్రాల్లో ఉన్న సాధారణ సమాచారం (వ్యక్తిగత న్యాయ నిర్ణయం కాదు)",
           "Hindi":"स्रोतों से सामान्य जानकारी (व्यक्तिगत कानूनी निष्कर्ष नहीं)",
           "English + Telugu":"Reference notes / మూల పత్రాల సమాచారం"}.get(language,
           "What the available references cover (not a verified legal conclusion)")
    return f"**{title}**\n\n"+"\n\n".join(notes)+"\n\n"
