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


# Natural-language shopping disputes need more than literal word matching.
_PRODUCT = re.compile(r"\b(?:product|goods|item|order|purchase|mobile|phone|seller|retailer|shop|online shopping)\b", re.I)
_DEFECT = re.compile(r"\b(?:damaged|defective|broken|faulty|defect|wrong item)\b", re.I)
_REMEDY = re.compile(r"\b(?:refund|return|replacement|replace|rights|complaint|remedy|remedies|compensation)\b", re.I)

def consumer_purchase_dispute(question):
    return bool(_PRODUCT.search(question) and _DEFECT.search(question) and _REMEDY.search(question))

def _same_page_text(passages, page):
    """Rejoin actual overlapping chunks of one known public source page.
    Fail closed if the supplied chunks do not have a recognizable overlap.
    """
    rows=[p for p in passages if not p.private and p.source_id=="VKL-009"
          and p.title=="Consumer Protection Act, 2019" and p.page==page
          and p.url.startswith("https://")]
    if not rows:return None
    text=compact(rows[0].text)
    for p in rows[1:]:
        following=compact(p.text)
        if following in text:continue
        overlap=next((n for n in range(min(len(text),len(following),250),24,-1)
                      if text.endswith(following[:n])),0)
        if not overlap:return None
        text+=following[overlap:]
    return rows[0],text

# Extract self-contained clauses only where start AND end anchors are present.
# Metadata and words are copied from the user-supplied public corpus; no new law.
_PURCHASE_EXCERPTS = (
    (21, r"39\.\s*\(1\) Where the District Commission is satisfied",
     r"\(d\) to pay such amount"),
    (10, r"\(viii\) refusing, after selling goods or rendering services,",
     r"\(ix\) disclosing"),
    (3, r'\(7\) ["“]consumer["”] means any person who',
     r'\(8\) ["“]consumer dispute["”]'),
)

def consumer_purchase_sources(passages,question):
    """Select complete, provenance-bearing purchase-dispute references."""
    if not consumer_purchase_dispute(question):return []
    from dataclasses import replace
    out=[]
    for page,start,end in _PURCHASE_EXCERPTS:
        result=_same_page_text(passages,page)
        if not result:continue
        p,text=result
        a=re.search(start,text,re.I)
        if not a:continue
        b=re.search(end,text[a.end():],re.I)
        if not b:continue
        # For section 39, the opening condition and the replacement/refund
        # clauses must remain together; never supply isolated remedies.
        excerpt=text[a.start():a.end()+b.start()].strip()
        if page==21 and not ("(b) to replace" in excerpt and "(c) to return" in excerpt):
            continue
        if page==3 and "offline or online transactions" not in excerpt:
            continue
        if len(excerpt)>2600:continue
        out.append(replace(p,text=excerpt))
    return out
