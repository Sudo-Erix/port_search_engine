import math
from django.db import transaction
from search_app.models import PageContent, Term, Posting


@transaction.atomic
def calculate_tfidf_and_norms():
    N = PageContent.objects.count()
    if N == 0:
        return

    print(f"[*] Starting TF-IDF Calculation for {N} pages...")

    terms_to_update = []
    for term in Term.objects.all():

        df = term.posting_set.count()
        if df > 0:
            term.idf = math.log(N / df)
            terms_to_update.append(term)

    Term.objects.bulk_update(terms_to_update, ['idf'], batch_size=1000)
    print(f"[*] Updated IDF for {len(terms_to_update)} terms.")
    postings_to_update = []
    for posting in Posting.objects.select_related('term').all():
        posting.weight = posting.tf * posting.term.idf
        postings_to_update.append(posting)
    Posting.objects.bulk_update(postings_to_update, ['weight'], batch_size=2000)
    print(f"[*] Updated Weights for {len(postings_to_update)} postings.")
    pages_to_update = []
    for page in PageContent.objects.all():
        page_postings = page.posting_set.all()

        sum_sq = sum(p.weight ** 2 for p in page_postings)
        page.page_norm = math.sqrt(sum_sq)
        pages_to_update.append(page)

    PageContent.objects.bulk_update(pages_to_update, ['page_norm'], batch_size=500)
    print("[*] TF-IDF and Norms calculation completed successfully.")
