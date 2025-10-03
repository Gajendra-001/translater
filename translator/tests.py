from django.test import TestCase, Client
from django.core.files.uploadedfile import SimpleUploadedFile
from unittest.mock import patch
from .models import TranslationJob


class ApiTests(TestCase):
    @patch('translator.services.translation_service.translate_text', return_value='hello world')
    @patch('translator.services.ocr_service.ocr_image', return_value=('नमस्ते', 95.0))
    def test_image_upload_api(self, mock_ocr, mock_translate):
        client = Client()
        image_bytes = b'\x89PNG\r\n'  # minimal bytes just to pass content-type
        upload = SimpleUploadedFile('test.png', image_bytes, content_type='image/png')
        res = client.post('/api/translate/', data={
            'source_language': 'nep',
            'file_upload': upload,
        })
        self.assertEqual(res.status_code, 201)
        self.assertEqual(TranslationJob.objects.count(), 1)
        job = TranslationJob.objects.first()
        self.assertEqual(job.status, 'completed')
        self.assertEqual(job.translated_text, 'hello world')
