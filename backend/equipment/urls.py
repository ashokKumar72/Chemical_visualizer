from django.urls import path
from .views import upload_csv, history, generate_pdf

urlpatterns = [
    path("upload/", upload_csv, name="upload_csv"),
    path("history/", history, name="history"),
    path("generate_pdf/<int:pk>/", generate_pdf, name="generate_pdf"),
]
