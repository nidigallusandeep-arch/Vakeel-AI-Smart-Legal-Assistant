"""Focused statutory heading groups from the bundled public source text.

Each passage contains verbatim opening paragraphs from one PDF page.
Discontinuities are marked explicitly. The headings do not replace a full
statutory analysis and must not be used to promise individual remedies.
"""
import re
from dataclasses import replace
CATEGORY="Statutory overview · selected opening paragraphs"
TITLE="Protection of Women from Domestic Violence Act, 2005"
SOURCE="VKL-020"
_HEADING=re.compile(r"(?m)^\s*(\d{1,3})\.\s*([^\n]{1,190}?)[.—–]+")
_QUESTION=re.compile(
    r"(?:(?:what(?: are| is)?|list|explain|describe) (?:the )?(?:legal )?"
    r"(?:protections?|remed(?:y|ies)|reliefs?|orders?)(?: (?:are|is) available)?"
    r" (?:against|for|under|in cases of) domestic violence(?: in india)?"
    r"|what protections does (?:the )?domestic violence act provide"
    r"|గృహ హింసకు వ్యతిరేకంగా (?:ఎలాంటి|ఏ) రక్షణలు (?:ఉన్నాయి|ఉంటాయి)"
    r"|घरेलू हिंसा के खिलाफ क्या कानूनी सुरक्षा है)",re.I)

def is_relief_overview(question):
    return bool(_QUESTION.fullmatch(" ".join(question.strip().rstrip("?.!").split())))

def domestic_relief_pages(pages):
    result=[]
    seen=set()
    for p in sorted(pages,key=lambda p:p.page):
        if p.private or p.source_id!=SOURCE or p.title!=TITLE or not p.url.startswith("https://"):continue
        matches=list(_HEADING.finditer(p.text))
        parts=[]
        for i,m in enumerate(matches):
            n=int(m[1])
            if n not in range(17,24):continue
            section=p.text[m.start():matches[i+1].start() if i+1<len(matches) else len(p.text)].strip()
            # First paragraph is the operative starting point. No mid-sentence
            # arbitrary clipping; if the paragraph is too long, retain only
            # the exact heading and identify it as an excerpt.
            paras=re.split(r"\n\s*\n",section)
            opening=paras[0].strip()
            if len(opening)>700:opening=p.text[m.start():m.end()].strip()
            parts.append(opening)
            seen.add(n)
        if parts:
            result.append(replace(p,text="\n\n[Further provisions omitted]\n\n".join(parts)+"\n\n[Continue in original statute]",category=CATEGORY))
    return result if seen==set(range(17,24)) else []

def focused_relief(passages,question):
    if not is_relief_overview(question):return []
    rows=sorted([p for p in passages if p.category==CATEGORY and p.source_id==SOURCE
                 and p.title==TITLE and not p.private and p.url.startswith("https://")],key=lambda p:p.page)
    numbers={int(m[1]) for p in rows for m in _HEADING.finditer(p.text)}
    return rows if numbers==set(range(17,24)) else []

def relief_reference_headings(passages,question):
    rows=focused_relief(passages,question)
    if not rows:return None
    headings=[(m[1],m[2].strip(),i) for i,p in enumerate(rows,1) for m in _HEADING.finditer(p.text)]
    return rows,headings
