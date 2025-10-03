import os
import mimetypes
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import TemplateView, ListView, View
from django.http import HttpResponse, JsonResponse
from django.urls import reverse
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import TranslationJob, TranslationHistory
from .forms import UploadForm
from .serializers import TranslationJobSerializer
from .services.ocr_service import ocr_image, load_image_from_bytes
from .services.translation_service import translate_text
from .services.pdf_processor import extract_text_with_pymupdf, pdf_to_images


class HomeView(TemplateView):
    template_name = 'translator/index.html'


class UploadView(View):
    template_name = 'translator/upload.html'

    def get(self, request):
        form = UploadForm()
        return render(request, self.template_name, {"form": form})

    def post(self, request):
        form = UploadForm(request.POST, request.FILES)
        if form.is_valid():
            job: TranslationJob = form.save(commit=False)
            job.status = 'processing'
            job.save()
            file_obj = job.file_upload
            extracted_text = ''
            confidence = None
            try:
                if file_obj.name.lower().endswith('.pdf'):
                    # Try direct text extraction first
                    tmp_path = file_obj.path
                    direct_text = extract_text_with_pymupdf(tmp_path)
                    if direct_text and len(direct_text.strip()) > 10:
                        extracted_text = direct_text[:2000]  # Limit text length
                    else:
                        # OCR fallback with limited processing
                        images = pdf_to_images(tmp_path, dpi=150)
                        texts = []
                        confs = []
                        lang = 'nep' if job.source_language == 'nep' else 'sin'
                        # Process only first 3 images to avoid timeout
                        for img in images[:3]:
                            try:
                                t, c = ocr_image(img, lang_code=lang)
                                if t:
                                    texts.append(t)
                                if c is not None:
                                    confs.append(c)
                            except Exception as e:
                                print(f"OCR error on page: {e}")
                                continue
                        extracted_text = "\n".join(texts)[:2000]  # Limit text length
                        confidence = sum(confs) / len(confs) if confs else None
                else:
                    # image
                    image = load_image_from_bytes(file_obj.read())
                    lang = 'nep' if job.source_language == 'nep' else 'sin'
                    extracted_text, confidence = ocr_image(image, lang_code=lang)
            except Exception:
                job.status = 'failed'
                job.save()
                return redirect(reverse('status', kwargs={'job_id': job.id}))

            job.extracted_text = extracted_text
            job.confidence_score = confidence
            job.translated_text = translate_text(extracted_text, job.source_language)
            job.status = 'completed'
            job.save()

            TranslationHistory.objects.create(
                job=job,
                original_text=extracted_text,
                translated_text=job.translated_text,
            )
            return redirect('history')
        return render(request, self.template_name, {"form": form})


class HistoryView(ListView):
    template_name = 'translator/history.html'
    model = TranslationJob
    paginate_by = 10
    ordering = ['-created_at']

    def get_queryset(self):
        qs = super().get_queryset()
        q = self.request.GET.get('q')
        if q:
            qs = qs.filter(translated_text__icontains=q)
        lang = self.request.GET.get('lang')
        if lang in ('nep', 'sin'):
            qs = qs.filter(source_language=lang)
        return qs


class DownloadView(View):
    def get(self, request, job_id):
        job = get_object_or_404(TranslationJob, id=job_id)
        response = HttpResponse(job.translated_text or '', content_type='text/plain')
        response['Content-Disposition'] = f'attachment; filename="translation_{job.id}.txt"'
        return response


class StatusView(View):
    def get(self, request, job_id):
        job = get_object_or_404(TranslationJob, id=job_id)
        data = TranslationJobSerializer(job).data
        return JsonResponse(data)


class TranslateAPIView(APIView):
    def post(self, request):
        serializer = TranslationJobSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        job = TranslationJob.objects.create(
            source_language=serializer.validated_data['source_language'],
            file_upload=serializer.validated_data['file_upload'],
            status='processing'
        )

        try:
            file_obj = job.file_upload
            extracted_text = ''
            confidence = None
            if file_obj.name.lower().endswith('.pdf'):
                tmp_path = file_obj.path
                direct_text = extract_text_with_pymupdf(tmp_path)
                if direct_text:
                    extracted_text = direct_text
                else:
                    images = pdf_to_images(tmp_path, dpi=300)
                    texts = []
                    confs = []
                    lang = 'nep' if job.source_language == 'nep' else 'sin'
                    for img in images:
                        t, c = ocr_image(img, lang_code=lang)
                        if t:
                            texts.append(t)
                        if c is not None:
                            confs.append(c)
                    extracted_text = "\n".join(texts)
                    confidence = sum(confs) / len(confs) if confs else None
            else:
                image = load_image_from_bytes(file_obj.read())
                lang = 'nep' if job.source_language == 'nep' else 'sin'
                extracted_text, confidence = ocr_image(image, lang_code=lang)

            job.extracted_text = extracted_text
            job.confidence_score = confidence
            job.translated_text = translate_text(extracted_text, job.source_language)
            job.status = 'completed'
            job.save()

            TranslationHistory.objects.create(
                job=job,
                original_text=extracted_text,
                translated_text=job.translated_text,
            )

            return Response(TranslationJobSerializer(job).data, status=status.HTTP_201_CREATED)
        except Exception as e:
            job.status = 'failed'
            job.save()
            return Response({'detail': 'Processing failed'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
