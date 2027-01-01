"""Local educational definitions backed by exact public statutory openings.

Only ordinary named-statute definitions or narrowly scoped educational
overviews in Fast / Simple / official mode qualify. The selected source must contain the expected purpose text.
No eligibility, effective-date, procedural, remedy, or case-specific claims
are inferred. Complex questions still require the existing generated-answer review.
"""
from __future__ import annotations

from dataclasses import asdict
import re
from reference_fallback import opening_reference, statute_title
from constitution_outline import is_overview, render_overview
from evidence_focus import consumer_rights_question, consumer_reference_quote

# Reviewed paraphrases of the bundled public opening statements; exact
# source ID and normalized evidence phrase guard against mismatched records.
# The source document, not a model or a user's wording, supplies the facts.
DEFINITIONS = {
    "VKL-002": (
        "provisions relating to offences",
        "BNS is an Indian law that deals with criminal offences. Its purpose is to bring together and amend the legal provisions concerning offences.",
        "BNS భారతదేశంలోని నేరాలకు సంబంధించిన చట్టం. నేరాలకు సంబంధించిన చట్ట నిబంధనలను ఏకీకరించడం, సవరించడం దీని ఉద్దేశం.",
        "BNS भारत में आपराधिक अपराधों से संबंधित कानून है। इसका उद्देश्य अपराधों से जुड़े कानूनी प्रावधानों को एकत्रित और संशोधित करना है।",
    ),
    "VKL-003": (
        "law relating to Criminal Procedure",
        "BNSS is an Indian law concerning criminal procedure. Its purpose is to bring together and amend the rules of criminal procedure.",
        "BNSS భారతదేశంలోని క్రిమినల్ ప్రక్రియకు సంబంధించిన చట్టం. క్రిమినల్ ప్రక్రియ నిబంధనలను ఏకీకరించడం, సవరించడం దీని ఉద్దేశం.",
        "BNSS भारत में आपराधिक प्रक्रिया से संबंधित कानून है। इसका उद्देश्य आपराधिक प्रक्रिया के नियमों को एकत्रित और संशोधित करना है।",
    ),
    "VKL-004": (
        "general rules and principles of evidence for fair trial",
        "BSA is an Indian evidence law. It sets out general rules and principles of evidence to support a fair trial.",
        "BSA భారతదేశంలోని సాక్ష్యాలకు సంబంధించిన చట్టం. న్యాయమైన విచారణ కోసం సాక్ష్యాల సాధారణ నియమాలు, సూత్రాలను నిర్దేశిస్తుంది.",
        "BSA भारत का साक्ष्य कानून है। यह निष्पक्ष सुनवाई के लिए साक्ष्य के सामान्य नियम और सिद्धांत निर्धारित करता है।",
    ),
    "VKL-009": (
        "protection of the interests of consumers",
        "The Consumer Protection Act aims to protect consumers' interests and establish authorities to handle and resolve consumer disputes effectively and in a timely manner.",
        "వినియోగదారుల ప్రయోజనాలను రక్షించడం, వారి వివాదాలను సకాలంలో సమర్థంగా పరిష్కరించేందుకు అధికార సంస్థలను ఏర్పాటు చేయడం ఈ చట్టం లక్ష్యం.",
        "उपभोक्ता संरक्षण अधिनियम का उद्देश्य उपभोक्ताओं के हितों की रक्षा करना और उनके विवादों के समयबद्ध तथा प्रभावी समाधान के लिए प्राधिकरण स्थापित करना है।",
    ),
    "VKL-038": (
        "citizens to secure access to information under the control of public authorities",
        "The RTI Act provides a framework for citizens to access information held by public authorities, with the aim of improving transparency and accountability.",
        "RTI చట్టం ప్రజా అధికార సంస్థల వద్ద ఉన్న సమాచారాన్ని పౌరులు పొందడానికి ఒక విధానాన్ని కల్పిస్తుంది. పారదర్శకత, జవాబుదారీతనాన్ని పెంపొందించడం దీని లక్ష్యం.",
        "RTI अधिनियम नागरिकों को सार्वजनिक प्राधिकरणों के पास मौजूद जानकारी तक पहुँच का ढाँचा देता है, ताकि पारदर्शिता और जवाबदेही बढ़े।",
    ),
    "VKL-030": (
        "laws relating to wages and bonus",
        "The Code on Wages is legislation intended to consolidate and amend the laws concerning wages and bonuses.",
        "వేతనాలు, బోనస్‌కు సంబంధించిన చట్టాలను ఏకీకరించడం, సవరించడం ఈ కోడ్ ఉద్దేశం.",
        "वेतन संहिता का उद्देश्य वेतन और बोनस से संबंधित कानूनों को एकत्रित और संशोधित करना है।",
    ),
    "VKL-031": (
        "laws relating to Trade Unions, conditions of employment",
        "The Industrial Relations Code concerns trade unions, employment conditions in industrial establishments, and investigation and settlement of industrial disputes.",
        "పారిశ్రామిక సంబంధాల కోడ్ కార్మిక సంఘాలు, పారిశ్రామిక సంస్థల ఉద్యోగ నిబంధనలు, పారిశ్రామిక వివాదాల విచారణ, పరిష్కారానికి సంబంధించినది.",
        "औद्योगिक संबंध संहिता ट्रेड यूनियनों, औद्योगिक प्रतिष्ठानों में रोजगार की शर्तों और औद्योगिक विवादों की जाँच तथा समाधान से संबंधित है।",
    ),
    "VKL-013": (
        "the right of individuals to protect their personal data and the need to process such personal data for lawful purposes",
        "The Digital Personal Data Protection Act addresses processing of digital personal data, balancing individuals' right to protect that data with processing for lawful purposes.",
        "డిజిటల్ వ్యక్తిగత డేటా రక్షణ చట్టం వ్యక్తిగత డేటా ప్రాసెసింగ్‌కు సంబంధించినది. వ్యక్తుల డేటా రక్షణ హక్కును, చట్టబద్ధమైన ప్రయోజనాల కోసం డేటాను ప్రాసెస్ చేయాల్సిన అవసరాన్ని గుర్తిస్తుంది.",
        "डिजिटल व्यक्तिगत डेटा संरक्षण अधिनियम डिजिटल व्यक्तिगत डेटा के प्रसंस्करण से संबंधित है। यह डेटा की रक्षा के अधिकार और वैध उद्देश्यों के लिए प्रसंस्करण की आवश्यकता दोनों को पहचानता है।",
    ),
}

SUPPORTED_TITLES = frozenset((
    "Bharatiya Nyaya Sanhita, 2023",
    "Bharatiya Nagarik Suraksha Sanhita, 2023",
    "Bharatiya Sakshya Adhiniyam, 2023",
    "Consumer Protection Act, 2019",
    "Right to Information Act, 2005",
    "Code on Wages, 2019",
    "Industrial Relations Code, 2020",
    "Digital Personal Data Protection Act, 2023",
))

# Article 21A is read from the bundled Constitution snapshot, not generated
# from a heading. Only exact educational questions are accepted.
_EDUCATION = re.compile(
    r"(?:(?:what is|define|explain|tell me about) (?:the )?)?"
    r"(?:right to education(?: in india| under the indian constitution)?|"
    r"article 21\s*a(?: of the indian constitution| of the constitution of india)?)"
    r"[?!.]?",re.I)
_EDUCATION_TEXT = (
    "21a. right to education.—the state shall provide free and "
    "compulsory education to all children of the age of six to fourteen years "
    "in such manner as the state may, by law, determine."
)

def education_question(question):
    q=" ".join(question.strip().split())
    return bool(_EDUCATION.fullmatch(q) or q.rstrip("?!。") in (
        "విద్యా హక్కు అంటే ఏమిటి","భారతదేశంలో విద్యా హక్కు ఏమిటి",
        "ఆర్టికల్ 21A అంటే ఏమిటి","शिक्षा का अधिकार क्या है","अनुच्छेद 21A क्या है"))

def education_answer(passages,language):
    for p in passages:
        if (p.private or p.source_id!="VKL-001" or p.title!="Constitution of India"
            or not p.url.startswith("https://www.legislative.gov.in/")):
            continue
        if _EDUCATION_TEXT not in " ".join(p.text.casefold().split()):
            continue
        en=("## Right to Education — Article 21A\n\n"
            "Article 21A of the Constitution of India requires the State to provide **free and compulsory education "
            "to all children aged 6 to 14 years**, in the manner determined by law. [S1]\n\n"
            "This is a general explanation of the constitutional provision. Individual eligibility and implementation depend on applicable law.")
        te=("## విద్యా హక్కు — ఆర్టికల్ 21A\n\n"
            "భారత రాజ్యాంగంలోని ఆర్టికల్ 21A ప్రకారం, చట్టం నిర్ణయించిన విధంగా **6 నుంచి 14 సంవత్సరాల వయస్సు గల పిల్లలందరికీ ఉచిత, నిర్బంధ విద్య** అందించాల్సిన బాధ్యత రాష్ట్రానిది. [S1]\n\n"
            "ఇది రాజ్యాంగ నిబంధనకు సాధారణ వివరణ. వ్యక్తిగత అర్హత, అమలు వర్తించే చట్టంపై ఆధారపడతాయి.")
        hi=("## शिक्षा का अधिकार — अनुच्छेद 21A\n\n"
            "भारतीय संविधान का अनुच्छेद 21A राज्य को कानून द्वारा निर्धारित तरीके से **6 से 14 वर्ष की आयु के सभी बच्चों को निःशुल्क और अनिवार्य शिक्षा** प्रदान करने का दायित्व देता है। [S1]\n\n"
            "यह संवैधानिक प्रावधान का सामान्य परिचय है। व्यक्तिगत पात्रता और कार्यान्वयन लागू कानून पर निर्भर करते हैं।")
        return {"Telugu":te,"Hindi":hi,"English + Telugu":en+"\n\n"+te}.get(language,en),[{"id":"S1",**asdict(p)}]
    return None

def eligible(question, prior, settings):
    return (not prior and settings.get("source_mode","official")=="official"
            and settings.get("generation_mode","fast")=="fast"
            and settings.get("style","Simple explanation")=="Simple explanation"
            and (statute_title(question) in SUPPORTED_TITLES or is_overview(question) or education_question(question)
                 or (settings.get("language","English")=="English" and consumer_rights_question(question))))

def _compact(value):
    return "".join(value.casefold().split())

def definition_answer(passages, question, prior, settings):
    if not eligible(question,prior,settings):return None
    if education_question(question):
        return education_answer(passages,settings.get("language","English"))
    if is_overview(question):
        return render_overview(passages,question,settings.get("language","English"))
    if consumer_rights_question(question):
        result=consumer_reference_quote(passages,question)
        if not result:return None
        rows,quotes=result
        body="**Consumer rights — statutory definition (source snapshot)**\n\n"+"\n\n".join(f"> {quote} [S{i}]" for i,quote in enumerate(quotes,1))
        body+="\n\nThis is the wording from the retrieved public source. It is not a determination of the remedies available in a particular dispute."
        return body,[{"id":f"S{i}",**asdict(p)} for i,p in enumerate(rows,1)]
    match=opening_reference(passages,question)
    if not match:return None
    p,opening=match
    definition=DEFINITIONS.get(p.source_id)
    if not definition or not p.url.startswith("https://") or _compact(definition[0]) not in _compact(opening):
        return None
    _,english,telugu,hindi=definition
    language=settings.get("language","English")
    if language=="Telugu":text=telugu
    elif language=="Hindi":text=hindi
    elif language=="English + Telugu":text=english+"\n\n"+telugu
    else:text=english
    footer={
        "English":"This explains the purpose stated in the source document, not its current applicability to a particular case.",
        "Telugu":"ఇది మూల పత్రంలో పేర్కొన్న ఉద్దేశాన్ని వివరిస్తుంది; నిర్దిష్ట కేసులో ప్రస్తుతం వర్తింపును నిర్ధారించదు.",
        "Hindi":"यह मूल दस्तावेज़ में बताए गए उद्देश्य का परिचय है, किसी खास मामले पर वर्तमान लागू होने का निष्कर्ष नहीं।",
        "English + Telugu":"This describes the source's purpose; applicability depends on the facts. నిర్దిష్ట కేసులో వర్తింపును నిర్ధారించదు.",
    }.get(language,"This describes the purpose stated in the source, not its applicability to a particular case.")
    content=f"## {p.title}\n\n{text} [S1]\n\n{footer}"
    return content,[{"id":"S1",**asdict(p)}]
