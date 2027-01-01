"""Constitution overview retrieval using the actual public source contents.

Contents establish headings and article titles, not detailed eligibility or
the operative text of a provision. The direct path is deliberately confined to
an educational overview; specific or multi-part questions use normal RAG.
"""
from __future__ import annotations

from dataclasses import asdict, replace
import re

CATEGORY = "Constitution · Part III contents"
TITLE = "Constitution of India"
SOURCE = "VKL-001"
_START = re.compile(r"(?mi)^\s*PART III\s*\n\s*FUNDAMENTAL RIGHTS\s*$")
_END = re.compile(r"(?mi)^\s*PART IV\s*$")
_QUESTION = re.compile(
    r"(?:(?:(?:please )?(?:what (?:is|are)|define|explain|list|name|tell me about) )?"
    r"(?:the |six |6 )?fundamental rights?(?: (?:in india|of india|under (?:the )?indian constitution|"
    r"under (?:the )?constitution(?: of india)?|in simple (?:words|language)))?"
    r"|(?:ప్రాథమిక|మౌలిక) హక్కులు(?: అంటే ఏమిటి| ఏమిటి| అంటే ఏంటి)?"
    r"|मौलिक अधिकार(?: क्या हैं| क्या है)?)", re.I)
_HEADINGS = (
    ("Right to Equality", "సమానత్వ హక్కు", "समानता का अधिकार"),
    ("Right to Freedom", "స్వేచ్ఛ హక్కు", "स्वतंत्रता का अधिकार"),
    ("Right against Exploitation", "దోపిడీకి వ్యతిరేక హక్కు", "शोषण के विरुद्ध अधिकार"),
    ("Right to Freedom of Religion", "మత స్వేచ్ఛ హక్కు", "धार्मिक स्वतंत्रता का अधिकार"),
    ("Cultural and Educational Rights", "సాంస్కృతిక, విద్యా హక్కులు", "सांस्कृतिक और शैक्षिक अधिकार"),
    ("Right to Constitutional Remedies", "రాజ్యాంగ పరిహారాల హక్కు", "संवैधानिक उपचारों का अधिकार"),
)
_GROUP = re.compile(r"^\s*("+"|".join(re.escape(h[0]) for h in _HEADINGS)+r"|General|Saving of Certain Laws)\s*$",re.I)
_ARTICLE = re.compile(r"^\s*(\d+[A-Z]?)\.\s+(.+)",re.I)

def is_overview(question):
    return bool(_QUESTION.fullmatch(" ".join(question.strip().rstrip("?.!").split())))

def outline_pages(pages):
    """Create bounded, verbatim page fragments with original page metadata."""
    out=[]; inside=False; previous=None
    for p in sorted(pages,key=lambda p:p.page):
        if p.private or p.source_id!=SOURCE or p.title!=TITLE or not p.url.startswith("https://"):
            continue
        # Only the printed contents (not the operative text).
        if not re.search(r"\bContents\b",p.text[:120],re.I):
            if inside:break
            continue
        start=_START.search(p.text)
        if start:inside=True
        if not inside:continue
        if previous is not None and p.page!=previous+1:return []
        end=_END.search(p.text)
        # Remove material belonging to the next Part. Keep page fragments
        # and explicit contents metadata, without adding substantive prose.
        text=p.text[:end.start() if end else len(p.text)].strip()
        if not text or len(text)>3500:return []
        out.append(replace(p,text=text,category=CATEGORY))
        previous=p.page
        if end:break
    if not out or end is None:return []
    return out

def groups_from_outline(rows):
    groups={}
    current=None
    for p in rows:
        if p.private or p.title!=TITLE or p.source_id!=SOURCE or p.category!=CATEGORY:
            return {}
        for line in p.text.splitlines():
            group=_GROUP.fullmatch(line)
            if group:
                current=next((h[0] for h in _HEADINGS if h[0].casefold()==group[1].casefold()),None)
                if current:groups.setdefault(current,[])
                continue
            if current:
                article=_ARTICLE.match(line)
                if article:
                    number=article[1].upper()
                    # In the final group, the remaining entries concern
                    # Parliament, martial law and implementation of Part III;
                    # only the actual remedies heading names the right.
                    if current==_HEADINGS[-1][0] and not re.search(r"^Remedies for enforcement of rights",article[2],re.I):
                        continue
                    groups[current].append((number,p))
    return groups if all(groups.get(h[0]) for h in _HEADINGS) else {}

def focused_sources(passages,question):
    if not is_overview(question):return []
    rows=sorted([p for p in passages if p.category==CATEGORY and p.source_id==SOURCE
                 and p.title==TITLE and not p.private and p.url.startswith("https://")],key=lambda p:p.page)
    if not rows or len(rows)>3 or not groups_from_outline(rows):return []
    return rows

def render_overview(passages,question,language="English",prefix="S"):
    """Source-driven group names and article numbers; zero model calls.

    The translations are UI labels only. Article numbers are extracted
    from the reference document, not a table of remembered answers.
    """
    rows=focused_sources(passages,question)
    if not rows:return None
    groups=groups_from_outline(rows)
    intro={
        "English":"**Fundamental rights** are the rights set out in Part III of the Constitution of India. Its contents list these principal groups:",
        "Telugu":"**ప్రాథమిక హక్కులు** భారత రాజ్యాంగంలోని మూడవ భాగంలో (Part III) పేర్కొన్న హక్కులు. అందులోని ప్రధాన విభాగాలు:",
        "Hindi":"**मौलिक अधिकार** भारत के संविधान के भाग III में दिए गए अधिकार हैं। इसकी विषय-सूची में ये मुख्य समूह हैं:",
        "English + Telugu":"**Fundamental rights (ప్రాథమిక హక్కులు)** are set out in Part III of the Constitution of India. ప్రధాన విభాగాలు:"
    }.get(language,"**Fundamental rights** are set out in Part III of the Constitution of India. Main groups:")
    footer={
        "English":"This is an overview of the Constitution's contents, not a complete statement of each Article. Conditions and exceptions depend on the actual provisions.",
        "Telugu":"ఇది రాజ్యాంగంలోని విషయ సూచిక ఆధారంగా ఇచ్చిన అవలోకనం మాత్రమే. ప్రతి ఆర్టికల్‌లోని షరతులు, మినహాయింపుల కోసం పూర్తి పాఠ్యం చూడాలి.",
        "Hindi":"यह संविधान की विषय-सूची का परिचय है, हर अनुच्छेद का पूरा विवरण नहीं। शर्तों और अपवादों के लिए मूल प्रावधान देखें।",
        "English + Telugu":"This is an overview of the contents; పూర్తి నిబంధనలు, షరతులు మరియు మినహాయింపుల కోసం అసలు ఆర్టికల్స్ చూడండి."
    }.get(language,"Read the actual Articles for conditions and exceptions.")
    lines=[intro+" ["+prefix+"1]",""]
    for english,telugu,hindi in _HEADINGS:
        entries=groups[english];numbers=[n for n,_ in entries]
        # Explicit list includes inserted Articles (e.g. 21A), and never
        # silently counts omitted provisions as active rights.
        label={"Telugu":telugu,"Hindi":hindi,"English + Telugu":english+" ("+telugu+")"}.get(language,english)
        loc="Article "+numbers[0] if len(numbers)==1 else "Articles "+", ".join(numbers)
        refs=" ".join(f"[{prefix}{i}]" for i,p in enumerate(rows,1) if any(x==p for _,x in entries))
        lines.append(f"- **{label}** — {loc}. {refs}")
    lines.extend(["",footer])
    return "\n".join(lines),[{"id":f"{prefix}{i}",**asdict(p)} for i,p in enumerate(rows,1)]
