import re
import math
from collections import Counter
from search_app.models import PageContent, Term, Posting

STOP_WORDS = {'the', 'is', 'in', 'at', 'of', 'on', 'and', 'a', 'to', 'for', 'it', 'with', 'as', 'by', 'this', 'that'}


def preprocess_text(text):
    text = text.lower()
    tokens = re.findall(r'[a-z0-9]+', text)
    processed = []
    for token in tokens:
        if token in STOP_WORDS:
            continue

        if token.endswith('ies'):
            token = token[:-3] + 'y'
        elif token.endswith('ing'):
            token = token[:-3]
        elif token.endswith('ed'):
            token = token[:-2]
        elif token.endswith('es'):
            token = token[:-2]
        elif token.endswith('ly'):
            token = token[:-2]
        elif token.endswith('s') and not token.endswith('ss'):
            token = token[:-1]

        if len(token) > 1:
            processed.append(token)
    return processed


def index_page(page_content_obj):

    tokens = preprocess_text(page_content_obj.raw_text)
    page_content_obj.preprocessed_tokens = tokens
    page_content_obj.save()

    counter = Counter(tokens)
    for word, count in counter.items():
        term_obj, _ = Term.objects.get_or_create(word=word)
        Posting.objects.create(term=term_obj, page=page_content_obj, tf=count)

