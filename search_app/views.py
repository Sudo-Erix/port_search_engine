# search_app/views.py
import re
from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.paginator import Paginator
from django.utils.html import escape
from django.utils.safestring import mark_safe

from .models import PDFDocument
from .forms import DocumentUploadForm
from .utils.processor import process_uploaded_pdf
from .utils.search_engine import search_documents


def generate_safe_snippet(raw_text: str, query: str, window: int = 160) -> str:

    if not raw_text:
        return ""

    clean_text = raw_text.strip()
    if not clean_text:
        return ""

    terms = [term.strip() for term in query.split() if term.strip()]
    if not terms:
        snippet_raw = clean_text[:window] + ("..." if len(clean_text) > window else "")
        return mark_safe(escape(snippet_raw))

    escaped_query_pattern = r'(' + '|'.join(re.escape(t) for t in terms) + r')'
    match = re.search(escaped_query_pattern, clean_text, re.IGNORECASE)

    if match:
        half_window = window // 2
        start_idx = max(0, match.start() - half_window)
        end_idx = min(len(clean_text), match.end() + half_window)
        snippet_raw = clean_text[start_idx:end_idx]
        prefix = "..." if start_idx > 0 else ""
        suffix = "..." if end_idx < len(clean_text) else ""
        snippet_raw = f"{prefix}{snippet_raw}{suffix}"
    else:
        snippet_raw = clean_text[:window] + ("..." if len(clean_text) > window else "")

    safe_text = escape(snippet_raw)
    escaped_highlight_pattern = r'(' + '|'.join(re.escape(escape(t)) for t in terms) + r')'
    highlighted = re.sub(
        escaped_highlight_pattern,
        r'<mark class="search-highlight">\1</mark>',
        safe_text,
        flags=re.IGNORECASE
    )
    return mark_safe(highlighted)


def search_view(request):
    query = request.GET.get('q', '').strip()
    formatted_results = []

    if query:
        raw_results = search_documents(query)

        for r in raw_results:
            page = r.get('page')
            if not page:
                continue

            raw_text = getattr(page, 'raw_text', '') or ''
            snippet = generate_safe_snippet(raw_text, query)

            doc = page.document
            doc_title = getattr(doc, 'title', None) or (doc.file.name.split('/')[-1] if doc.file else "سند نامشخص")

            # نگاشت دقیق فیلدها منطبق بر متغیرهای قالب (Template Variables)
            formatted_results.append({
                'document_title': doc_title,
                'page_number': page.page_number,
                'score': float(r.get('score', 0.0)),
                'file_url': doc.file.url if doc.file else '',
                'snippet': snippet,
            })

    paginator = Paginator(formatted_results, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'query': query,
        'results': page_obj.object_list,
        'page_obj': page_obj,
        'is_paginated': page_obj.has_other_pages(),
    }

    return render(request, 'search_app/search_results.html', context)


def dashboard_view(request):
    documents = PDFDocument.objects.all().order_by('-uploaded_at')

    if request.method == 'POST':
        form = DocumentUploadForm(request.POST, request.FILES)
        if form.is_valid():
            new_doc = form.save()
            success = process_uploaded_pdf(new_doc.id)

            if success:
                messages.success(request, f'سند "{new_doc.title}" با موفقیت آپلود و پردازش شد.')
            else:
                messages.error(request, 'آپلود انجام شد اما در پردازش PDF خطایی رخ داد.')

            return redirect('dashboard')
    else:
        form = DocumentUploadForm()

    context = {
        'form': form,
        'documents': documents
    }
    return render(request, 'search_app/dashboard.html', context)
