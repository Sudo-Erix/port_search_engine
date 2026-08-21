
from django.contrib import admin
from .models import PDFDocument, PageContent, Term, Posting

@admin.register(PDFDocument)
class PDFDocumentAdmin(admin.ModelAdmin):
    list_display = ('title', 'document_code', 'status', 'page_count', 'uploaded_at')
    list_filter = ('status',)
    search_fields = ('title', 'document_code')

@admin.register(PageContent)
class PageContentAdmin(admin.ModelAdmin):

    list_display = ('document', 'page_number', 'page_norm')
    search_fields = ('document__title', 'raw_text')

@admin.register(Term)
class TermAdmin(admin.ModelAdmin):
    list_display = ('word', 'idf')
    search_fields = ('word',)

@admin.register(Posting)
class PostingAdmin(admin.ModelAdmin):
    list_display = ('term', 'page', 'tf', 'weight')
    search_fields = ('term__word', 'page__document__title')
