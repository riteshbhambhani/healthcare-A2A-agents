import re
import logging

log = logging.getLogger("backend.guardrails")

DISALLOWED_PATTERNS=[re.compile(r"\b\d{3}-?\d{2}-?\d{4}\b"), re.compile(r"\b\d{16}\b")]
SENSITIVE_TERMS=['social security','credit card','ssn']

def block_sensitive(text:str)->str|None:
    t=(text or '').lower()
    if any(term in t for term in SENSITIVE_TERMS):
        log.info("Guardrail blocked sensitive term text_preview=%s", (t[:80] + "...") if len(t) > 80 else t)
        return "For your privacy, please don't share SSNs or credit card numbers."
    for p in DISALLOWED_PATTERNS:
        if p.search(text or ''):
            log.info("Guardrail blocked sensitive pattern text_preview=%s", (text[:80] + "...") if len(text or '') > 80 else text)
            return "For your privacy, please don't share SSNs or credit card numbers."
    return None

ID_PAT={'member':re.compile(r"\bM\d{4}\b"), 'claim':re.compile(r"\bC\d{4}\b"), 'provider':re.compile(r"\bP\d{4}\b")}

def extract_ids(text:str):
    ids = {k+"_id": (m.group(0) if (m:=rx.search(text or '')) else None) for k,rx in ID_PAT.items()}
    log.info("Extracted ids=%s from message_preview=%s", ids, (text[:80] + "...") if len(text or '') > 80 else text)
    return ids
