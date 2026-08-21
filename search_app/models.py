from django.db import models

class PDFDocument(models.Model):
    class ProcessingStatus(models.TextChoices):
        PENDING = 'PENDING', 'در انتظار'
        PROCESSING = 'PROCESSING', 'در حال پردازش'
        COMPLETED = 'COMPLETED', 'تکمیل شده'
        FAILED = 'FAILED', 'خطا در پردازش'

    title = models.CharField(max_length=255)
    file = models.FileField(upload_to='pdfs/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=ProcessingStatus.choices, default=ProcessingStatus.PENDING)
    page_count = models.IntegerField(default=0)
    document_code = models.CharField(max_length=50, blank=True, null=True)

    def __str__(self):
        return self.title

class PageContent(models.Model):
    document = models.ForeignKey(PDFDocument, on_delete=models.CASCADE, related_name='pages')
    page_number = models.IntegerField()
    raw_text = models.TextField()
    # فیلدهای جدید برای موتور جستجو
    preprocessed_tokens = models.JSONField(default=list, blank=True)
    page_norm = models.FloatField(default=0.0) # اندازه بردار صفحه |D|

    class Meta:
        unique_together = ('document', 'page_number')

    def __str__(self):
        return f"{self.document.document_code}_p{self.page_number}"


class Term(models.Model):
    word = models.CharField(max_length=100, unique=True, db_index=True)
    idf = models.FloatField(default=0.0) # Inverse Document Frequency

    def __str__(self):
        return self.word

class Posting(models.Model):
    term = models.ForeignKey(Term, on_delete=models.CASCADE)
    page = models.ForeignKey(PageContent, on_delete=models.CASCADE)
    tf = models.IntegerField(default=0) # Term Frequency
    weight = models.FloatField(default=0.0) # W = TF * IDF

    class Meta:
        # جستجوی سریع روی ترکیبات واژه و صفحه
        indexes = [models.Index(fields=['term', 'page'])]
