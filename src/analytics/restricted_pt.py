"""Pure local Portuguese comment helpers. No source reader, persistence or network."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import log
import re
import unicodedata

STOP_WORDS_V1=frozenset("a as ao aos da das de do dos e em na nas no nos o os ou para pela pelas pelo pelos por que se um uma uns umas".split())
# Drop the entire document on plausible identifiers instead of emitting a placeholder token.
PRIVATE=re.compile(r"https?://|www\.|\S+@\S+|\d(?:[ .()/-]*\d){4,}|\b(?:cpf|rg|cep)\b",re.IGNORECASE)
TERMS=re.compile(r"[a-zà-öø-ÿ]+",re.IGNORECASE)


def term_counts(text,stop_words=STOP_WORDS_V1):
    original=unicodedata.normalize("NFC",text.strip()).casefold()
    if not original or PRIVATE.search(original):
        return None
    words=TERMS.findall(original)
    kept=[w for w in words if w not in stop_words and len(w)>1]
    result=Counter(kept)
    # Pairs must be consecutive in the original sequence. Keep negation (não).
    result.update(f"{a} {b}" for a,b in zip(words,words[1:]) if a in kept and b in kept)
    return result or None


def select_strata(metadata,limit,seed):
    """Takes local row positions and (delay, score, month) strata, never writes identifiers."""
    groups=defaultdict(list)
    for position,stratum in metadata:
        groups[stratum].append((sha256(f"{seed}:{position}".encode()).digest(),position))
    return {key:tuple(i for _,i in sorted(rows)[:limit]) for key,rows in groups.items()}


def tfidf_counts(documents,minimum):
    """Candidate reviewer vocabulary. Caller must keep this output local pending review."""
    docs=[counts for counts in documents if counts]
    frequency=Counter()
    for counts in docs:
        frequency.update(counts.keys())
    score=defaultdict(float)
    for counts in docs:
        total=sum(counts.values())
        for term,n in counts.items():
            if frequency[term]>=minimum:
                score[term]+=n/total*(1+log((len(docs)+1)/(frequency[term]+1)))
    return {term:(frequency[term],score[term]/len(docs)) for term in sorted(score)}


def kappa(first,second):
    if not first or first.keys()!=second.keys():
        return None
    n=len(first)
    a,b=Counter(first.values()),Counter(second.values())
    observed=sum(first[k]==second[k] for k in first)/n
    expected=sum(a[key]*b[key] for key in a.keys()|b.keys())/(n*n)
    return (observed-expected)/(1-expected) if expected<1 else None
