"""Evidence-first retrieval for exact statutory definitions; not legal advice.

Keep unchanged, provenance-bearing passages, and only apply focused routing
when the original user question is an explicit educational definition.
"""
from __future__ import annotations
import re

_CONSUMER = re.compile(
    r"^(?:(?:please )?(?:what (?:are|is)|list|explain|define|tell me about) "
    r"(?:the |my |six |6 )?consumer rights(?: (?:under (?:the )?consumer protection act(?:,? 2019)?|in india))?(?: in simple (?:words|language))?"
    r"|consumer rights(?: in india)?|వినియోగదారుల హక్కులు(?: ఏమిటి)?|उपभोक्ता अधिकार(?: क्या हैं)?)"
    r"[.!?]*$",re.I)
_OPEN = re.compile(r'\(9\)\s*["“]consumer rights["”]\s+includes\s*[,—–-]*',re.I)
_NEXT = re.compile(r'\(iii\)\s*the right to be assured', re.I)
_LAST = re.compile(r'\(vi\)\s*the right to consumer awareness\s*;',re.I)

def compact(text):
    return " ".join(text.split())

def consumer_rights_question(question):
    return bool(_CONSUMER.fullmatch(compact(question.strip())))

def consumer_rights_sources(passages, question):
    if not consumer_rights_question(question):
        return []
    public=[p for p in passages if not p.private and p.source_id=="VKL-009"
            and p.title=="Consumer Protection Act, 2019" and p.url.startswith("https://")]
    anchor=[p for p in public if _OPEN.search(p.text)
            and re.search(r'\(ii\)\s*the right to be informed',p.text,re.I)]
    if not anchor:
        return []
    # Prefer a complete passage rather than a truncated overlap at a chunk edge.
    first=min(anchor,key=lambda p:(p.page,len(p.text)))
    next_page=[p for p in public if first.page<=p.page<=first.page+1
               and _NEXT.search(p.text) and _LAST.search(p.text)]
    if not next_page:
        return []
    second=min(next_page,key=lambda p:(p.page,len(p.text)))
    return [first,second]

_SIMPLE = re.compile(r'^(?:what (?:is|are)|define|meaning of|explain) (?:the |a |an )?([\w -]{2,65})[?.!]*$',re.I)
def definition_priority(passages,question,k):
    """Prefer an exact definition in quoted statutory text for a short term.

    This is a recall aid, not a conclusion; full review remains mandatory.
    Never prioritize a private document using public-law definition rules.
    """
    if k<1:return []
    from constitution_outline import focused_sources
    outline=focused_sources(passages,question)
    if outline and len(outline)<=k:return outline
    consumer=consumer_rights_sources(passages,question)
    if consumer:return consumer[:k]
    match=_SIMPLE.fullmatch(compact(question.strip()))
    if not match:return []
    term=match.group(1).strip()
    if len(term.split())>5 or re.search(r'\b(?:my|me|i|you|today|current|in india|under|procedure|deadline|how|why)\b',term,re.I):
        return []
    phrase=r'\s+'.join(re.escape(w) for w in term.split())
    pattern=re.compile(r'["“]'+phrase+r'["”]\s+(?:means|includes)\b',re.I)
    matches=[p for p in passages if not p.private and p.source_id.startswith("VKL-")
             and pattern.search(p.text)]
    # Multiple laws may define a term differently; never pretend one governs.
    matches.sort(key=lambda p:(p.page,len(p.text)))
    out=[]; seen=set()
    for p in matches:
        if p.source_id in seen: continue
        out.append(p);seen.add(p.source_id)
        if len(out)>=min(2,k):break
    return out

def consumer_reference_quote(passages,question):
    """Exact source excerpt for a failed review; no rejected model prose."""
    rows=consumer_rights_sources(passages,question)
    if len(rows)!=2:return None
    first,second=rows
    a=compact(first.text);b=compact(second.text)
    start=_OPEN.search(a)
    continuation=_NEXT.search(b)
    last=_LAST.search(b)
    if not (start and continuation and last):return None
    # The anchor contains complete clauses i and ii. End after clause vi
    # on the continuation page, before the next statutory definition.
    body1=a[start.end():].strip()
    end2=last.end()
    body2=b[continuation.start():end2].strip()
    # Preserve words from the original source; only whitespace is normalized.
    if not body1.endswith(";"):return None
    return rows,(body1,body2)

def definition_reference_quotes(passages,question):
    """Small exact excerpts for simple definition questions after failed review.

    Each excerpt is only a source fragment, not a complete legal definition.
    Never assert applicability or translate a source using a rejected draft.
    """
    match=_SIMPLE.fullmatch(compact(question.strip()))
    if not match:return []
    term=match.group(1).strip()
    phrase=r'\s+'.join(re.escape(w) for w in term.split())
    pattern=re.compile(r'["“]'+phrase+r'["”]\s+(?:means|includes)\b',re.I)
    out=[]
    for p in definition_priority(passages,question,2):
        body=compact(p.text)
        found=pattern.search(body)
        if not found:continue
        end=body.find(";",found.end())
        # Without a recognizable boundary or if the fragment is very long,
        # prefer the expandable reference panel to a misleading truncation.
        if end<0 or end-found.start()>800:continue
        out.append((p,body[found.start():end+1]))
    return out
