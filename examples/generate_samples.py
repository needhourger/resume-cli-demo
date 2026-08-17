"""Script to generate sample PDFs for testing and demonstration using reportlab."""
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


def create_standard_pdf(output_path: Path, text: str):
    """Generate a standard PDF file using reportlab."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(output_path), pagesize=letter)
    c.setFont("Helvetica", 11)
    
    y = 750
    for line in text.split("\n"):
        if line.strip():
            c.drawString(50, y, line)
        y -= 18
        if y < 50:
            c.showPage()
            c.setFont("Helvetica", 11)
            y = 750
            
    c.save()


def create_empty_pdf(output_path: Path):
    """Generate a PDF file with an empty page (no text content)."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(output_path), pagesize=letter)
    c.showPage()
    c.save()


def generate_all_samples():
    examples_dir = Path(__file__).parent
    
    resume_text = """Alex Zhang (Full Stack Engineer)
Phone: 13800138000
Email: zhangsan@example.com
City: Beijing

Education:
- School: Beihang University, Major: Computer Science, Degree: Master, Graduation: 2024.06
- School: Beihang University, Major: Software Engineering, Degree: Bachelor, Graduation: 2021.06

Skills:
Python, Golang, Docker, FastAPI, React, Vue, PostgreSQL, Redis, Git, Kubernetes, Linux, Typer, Pydantic

Experience:
Full Stack Engineer at Tech Corp (2022 - Present)
- Developed AI-powered document processing services using Python, FastAPI and LLM APIs.
- Designed high-throughput microservices architecture with Redis caching and PostgreSQL.
- Implemented robust CLI tools and CI/CD pipelines reducing deployment time by 40%.
"""

    # 1. Standard Sample Resume PDF
    sample_resume_pdf = examples_dir / "sample_resume.pdf"
    create_standard_pdf(sample_resume_pdf, resume_text)
    print(f"Generated: {sample_resume_pdf}")

    # 2. Empty Content PDF
    empty_pdf = examples_dir / "empty_sample.pdf"
    create_empty_pdf(empty_pdf)
    print(f"Generated: {empty_pdf}")

    # 3. Corrupted Sample File
    corrupted_pdf = examples_dir / "corrupted_sample.pdf"
    corrupted_pdf.write_bytes(b"%PDF-INVALID_AND_CORRUPTED_STREAM_DATA_ABC123")
    print(f"Generated: {corrupted_pdf}")


if __name__ == "__main__":
    generate_all_samples()
