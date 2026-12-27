"""Safe fallback: source retrieval, not a generated legal conclusion."""
from __future__ import annotations
from dataclasses import asdict
import re

# Exact, ordinary statute-name questions only. No dispute or deadline inference.
_STATUTES={
    "bns":"Bharatiya Nyaya Sanhita, 2023", "bharatiya nyaya sanhita":"Bharatiya Nyaya Sanhita, 2023",
    "bnss":"Bharatiya Nagarik Suraksha Sanhita, 2023","bharatiya nagarik suraksha sanhita":"Bharatiya Nagarik Suraksha Sanhita, 2023",
    "bsa":"Bharatiya Sakshya Adhiniyam, 2023","bharatiya sakshya adhiniyam":"Bharatiya Sakshya Adhiniyam, 2023",
    "consumer protection act":"Consumer Protection Act, 2019",
    "rti":"Right to Information Act, 2005","right to information act":"Right to Information Act, 2005",
    "indian contract act":"Indian Contract Act, 1872",
    "code on wages":"Code on Wages, 2019",
    "industrial relations code":"Industrial Relations Code, 2020",
    "digital personal data protection act":"Digital Personal Data Protection Act, 2023",
}
def statute_title(question):
    q=re.sub(r"\s+"," ",question.strip().casefold()).rstrip("?.!")
    m=re.fullmatch(r"(?:what is|define|explain) (?:the )?(.+)",q)
    if not m:m=re.fullmatch(r"(.+?)\s+(?:అంటే ఏమిటి|అంటే ఏంటి|क्या है)",q)
    if not m:return None
    raw=m.group(1)
    year=re.search(r"(\d{4})$",raw)
    name=re.sub(r",?\s+\d{4}$","",raw).strip()
    title=_STATUTES.get(name)
    if year and title and not title.endswith(year.group(1)):return None
    return title

def opening_reference(passages,question):
    """Match the real public source and quote its own purpose, when available."""
    title=statute_title(question)
    if not title:return None
    for p in passages:
        if p.private or p.title!=title or not 1<=p.page<=6:continue
        # The phrase must originate in the named statute's opening material.
        if not re.search(r"\b(?:Act|Sanhita|Adhiniyam|Code)\b",p.title,re.I):continue
        match=re.search(r"\bAn\s+Act\s+to\s+.{12,800}?(?:\.(?=\s|$))",p.text,re.I|re.S)
        if match:
            quote=re.sub(r"\s+"," ",match.group()).strip()
            return p,quote
    return None

def prioritize_opening(index,question,rows,k):
    title=statute_title(question)
    if not title:return rows[:k]
    match=opening_reference(index.passages,question)
    if not match:return rows[:k]
    p,_=match
    return ([p]+[row for row in rows if (row.source_id,row.page)!=(p.source_id,p.page)])[:k]

def candidate_rows(passages,limit=3):
    # No new search, no claim of support, no extra provider calls.
    return [{"id":f"R{i}",**asdict(p)} for i,p in enumerate(passages[:limit],1)]

def fallback_answer(question,passages,language,reason):
    """Only a labeled verbatim public opening quotation or reference notice.

    No model draft is passed into this function. Private source excerpts can
    be listed (after existing consent) but never described as public law.
    """
    notices={
        "review_budget":"The automated review ran out of its response budget.",
        "review_invalid":"The automated review did not return a usable structured result.",
        "review_unavailable":"The automated review could not be completed.",
        "revision_unavailable":"The revised answer could not be completed.",
        "unsupported_claims":"The draft contained claims that the review could not adequately substantiate.",
        "no_evidence":"No sufficient supporting evidence was available.",
    }
    explanation=notices.get(reason,"The automated answer check did not complete.")
    # For English use a precise reason; other languages use a translated
    # common notice, followed by source headings in the original language.
    intro={
        "English":explanation+" The unreviewed draft was discarded.",
        "Telugu":"సమాధాన పరిశీలన పూర్తి కాలేదు లేదా తగిన ఆధారాలు లభించలేదు. నిర్ధారించని ముసాయిదాను చూపించడం లేదు.",
        "Hindi":"उत्तर की जाँच पूरी नहीं हुई या पर्याप्त समर्थन नहीं मिला। बिना जाँच का मसौदा नहीं दिखाया गया है।",
        "English + Telugu":explanation+" నిర్ధారించని ముసాయిదాను చూపించడం లేదు.",
    }.get(language,explanation)
    rows=candidate_rows(passages)
    if not rows:
        guidance={"English":"Try a shorter or more specific question, or switch to Advanced mode.",
                  "Telugu":"చిన్న లేదా మరింత నిర్దిష్టమైన ప్రశ్న అడగండి. అవసరమైతే Advanced mode ప్రయత్నించండి.",
                  "Hindi":"छोटा या अधिक विशिष्ट प्रश्न पूछें, या Advanced मोड आज़माएँ।",
                  "English + Telugu":"Try a shorter question or Advanced mode. మరింత నిర్దిష్టంగా అడగండి."}.get(language,"Try a shorter question or Advanced mode.")
        return intro+"\n\n"+guidance,[]
    match=opening_reference(passages,question)
    if match:
        passage,quote=match
        # Ensure the actual quoted passage is available in the visible reference panel.
        rows=candidate_rows([passage]+[p for p in passages if p is not passage])
        heading={"English":"Reference from the document (original English text)",
                 "Telugu":"చట్టపరమైన మూల పత్రం (అసలు ఆంగ్ల పాఠ్యం)",
                 "Hindi":"मूल कानूनी दस्तावेज़ (अंग्रेज़ी पाठ)",
                 "English + Telugu":"Source reference / మూల పత్రం"}.get(language,"Original source reference")
        body=f"**{heading}**\n\n**{passage.title}**\n\n> {quote}\n\n"
    else:
        from tenancy_updates import fallback_notes
        body=fallback_notes(rows,language)
    end={"English":"**Retrieved references — not a verified legal conclusion.** Open the excerpts below. They may be incomplete or not applicable to your facts. For a fuller explanation, try Advanced mode or a more specific question.",
         "Telugu":"**క్రింది మూల పత్రాలు — నిర్ధారించిన న్యాయ సమాధానం కాదు.** అవి అసంపూర్ణంగా ఉండవచ్చు లేదా మీ పరిస్థితికి వర్తించకపోవచ్చు. మరింత నిర్దిష్టంగా అడగండి.",
         "Hindi":"**नीचे मिले स्रोत — सत्यापित कानूनी निष्कर्ष नहीं।** ये अधूरे हो सकते हैं या आपके मामले पर लागू नहीं हो सकते। अधिक विशिष्ट प्रश्न पूछें।",
         "English + Telugu":"**Retrieved references, not a verified legal conclusion.** ఇవి నిర్ధారించిన న్యాయ సమాధానం కాదు. Open the excerpts below."}.get(language,"Retrieved references are not a verified legal conclusion.")
    return intro+"\n\n"+body+end,rows
