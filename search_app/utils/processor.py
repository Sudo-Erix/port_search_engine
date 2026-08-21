import fitz  # PyMuPDF
import threading
from search_app.models import PDFDocument, PageContent
from .indexer import index_page
from .tfidf_calculator import calculate_tfidf_and_norms

def _process_pdf_background(document_id):

    try:
        document = PDFDocument.objects.get(id=document_id)
        if not document.document_code:
            document.document_code = f"f{document.id}"

        document.status = 'PROCESSING'
        document.save()  # <--- حیاتی: ذخیره تغییرات قبل از شروع حلقه صفحات

        pdf_file = fitz.open(document.file.path)
        total_pages = len(pdf_file)

        for page_num in range(total_pages):
            page = pdf_file.load_page(page_num)
            text = page.get_text("text")

            page_obj = PageContent.objects.create(
                document=document,
                page_number=page_num + 1,
                raw_text=text
            )
            index_page(page_obj)

        calculate_tfidf_and_norms()

        document.page_count = total_pages
        document.status = 'COMPLETED'
        document.save()

    except Exception as e:
        print(f"Error in background processing for doc {document_id}: {str(e)}")

        try:
            document = PDFDocument.objects.get(id=document_id)
            document.status = 'FAILED'
            document.save()
        except:
            pass


def process_uploaded_pdf(document_id):

    thread = threading.Thread(target=_process_pdf_background, args=(document_id,))
    thread.daemon = True
    thread.start()
    return True
