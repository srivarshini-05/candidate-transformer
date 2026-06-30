from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from pathlib import Path

Path("inputs").mkdir(exist_ok=True)

doc = SimpleDocTemplate("inputs/resume1.pdf")
styles = getSampleStyleSheet()

content = [
    Paragraph("<b>John Doe</b>", styles["Heading1"]),
    Paragraph("Email: john.doe@gmail.com", styles["Normal"]),
    Paragraph("Phone: +91 9876543210", styles["Normal"]),
    Paragraph("Location: Bangalore", styles["Normal"]),
    Paragraph("Skills: Python, SQL, Git, Machine Learning", styles["Normal"]),
    Paragraph("Experience: Software Engineer at ABC Technologies", styles["Normal"]),
]

doc.build(content)

print("✅ Sample resume created: inputs/resume1.pdf")