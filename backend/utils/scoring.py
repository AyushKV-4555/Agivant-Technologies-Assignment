from rapidfuzz import fuzz

def name_match_score(old_name, ext_old, new_name, ext_new):

    if not ext_old:
        return 0
    score1 = fuzz.partial_ratio(old_name.lower(), ext_old.lower())
    
    if ext_new:
        score2 = fuzz.partial_ratio(new_name.lower(), ext_new.lower())
    else:
        score2 = 0
    return (score1 * 0.6) + (score2 * 0.4)


def document_score(text):

    if not text:
        return 0

    keywords = ["marriage", "certificate", "registration"]

    score = 0
    for k in keywords:
        if k.lower() in text.lower():
            score += 30

    return min(score, 100)