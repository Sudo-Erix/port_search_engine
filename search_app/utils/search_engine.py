
import math
from collections import Counter
from search_app.models import Term, PageContent
from .indexer import preprocess_text


def search_documents(query_text, top_k=10):
    tokens = preprocess_text(query_text)
    if not tokens:
        return []

    q_counter = Counter(tokens)
    q_norm_sq = 0.0
    query_weights = {}


    for word, count in q_counter.items():
        try:
            term = Term.objects.get(word=word)
            weight = count * term.idf
            query_weights[term] = weight
            q_norm_sq += weight ** 2
        except Term.DoesNotExist:
            continue

    if q_norm_sq == 0:
        return []

    q_norm = math.sqrt(q_norm_sq)
    scores = {}


    for term, q_weight in query_weights.items():
        postings = term.posting_set.select_related('page__document')
        for posting in postings:
            page = posting.page
            if page not in scores:
                scores[page] = 0.0
            scores[page] += q_weight * posting.weight


    results = []
    for page, dot_product in scores.items():
        if page.page_norm > 0:
            sim = dot_product / (q_norm * page.page_norm)

            if sim > 0:
                results.append({
                    'page': page,
                    'document_title': page.document.title,
                    'page_number': page.page_number,
                    'score': round(sim, 4),
                    'file_url': page.document.file.url
                })


    results.sort(key=lambda x: x['score'], reverse=True)
    return results[:top_k]
