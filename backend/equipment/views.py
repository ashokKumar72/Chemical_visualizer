from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import EquipmentDataset
from .utils import analyze_csv
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from django.http import HttpResponse

@api_view(["POST"])
def upload_csv(request):
    file = request.FILES.get("file")
    if not file:
        return Response({"error": "No file uploaded"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        data, summary = analyze_csv(file)
    except ValueError as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    # Save to DB
    dataset = EquipmentDataset.objects.create(filename=file.name, summary=summary)

    # Keep only last 5 uploads
    qs = EquipmentDataset.objects.order_by("-uploaded_at")
    if qs.count() > 5:
        for d in qs[5:]:
            d.delete()

    return Response({"id": dataset.id, "data": data, "summary": summary}, status=status.HTTP_201_CREATED)


@api_view(["GET"])
def history(request):
    datasets = EquipmentDataset.objects.order_by("-uploaded_at")[:5]
    return Response([
        {
            "id": d.id,  # added ID for PDF download
            "filename": d.filename,
            "uploaded_at": d.uploaded_at,
            "summary": d.summary
        } for d in datasets
    ])


@api_view(["GET"])
def generate_pdf(request, pk):
    try:
        dataset = EquipmentDataset.objects.get(id=pk)
    except EquipmentDataset.DoesNotExist:
        return Response({"error": "Dataset not found"}, status=404)

    # Create PDF in memory
    response = HttpResponse(content_type="application/pdf")
    response['Content-Disposition'] = f'attachment; filename="{dataset.filename}_summary.pdf"'

    c = canvas.Canvas(response, pagesize=letter)
    width, height = letter

    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, height - 50, f"Chemical Equipment Report: {dataset.filename}")

    c.setFont("Helvetica", 12)
    y = height - 100
    summary = dataset.summary

    c.drawString(50, y, f"Total Equipment: {summary.get('total_equipment', 0)}")
    y -= 20
    c.drawString(50, y, f"Average Flowrate: {summary.get('avg_flowrate', 0)}")
    y -= 20
    c.drawString(50, y, f"Average Pressure: {summary.get('avg_pressure', 0)}")
    y -= 20
    c.drawString(50, y, f"Average Temperature: {summary.get('avg_temperature', 0)}")
    y -= 30

    c.drawString(50, y, "Equipment Type Distribution:")
    y -= 20

    for eq_type, count in summary.get("equipment_type_distribution", {}).items():
        c.drawString(60, y, f"{eq_type}: {count}")
        y -= 15

    c.showPage()
    c.save()

    return response
