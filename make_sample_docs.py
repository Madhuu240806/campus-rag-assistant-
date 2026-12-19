"""Creates made-up sample PDFs. Needs: pip install reportlab (only to regenerate)."""
from pathlib import Path
from reportlab.platypus import Paragraph, SimpleDocTemplate, PageBreak
from reportlab.lib.styles import getSampleStyleSheet

DOCS = {
    "public/student_handbook.pdf": [
        "SAMPLE DATA. Attendance rule: students need a minimum attendance of 75 percent to write the semester examinations.",
        "SAMPLE DATA. Library: the library is open from 8 AM to 8 PM. A student may borrow 3 books for 14 days.",
        "SAMPLE DATA. Hostel: hostel students must return to the hostel by 9 PM.",
    ],
    "faculty/faculty_circular.pdf": [
        "SAMPLE DATA. Confidential: internal examination question papers must be submitted to the exam cell 10 days before the test.",
        "SAMPLE DATA. Confidential: the faculty review meeting is held on the first Friday of every month.",
    ],
}

for name, pages in DOCS.items():
    path = Path(__file__).parent / "docs" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    story = []
    for text in pages:
        story += [Paragraph(text, getSampleStyleSheet()["Normal"]), PageBreak()]
    SimpleDocTemplate(str(path)).build(story[:-1])
