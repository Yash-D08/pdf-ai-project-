# Test Files

## Sample PDF

For testing PDF extraction, you can use any PDF file. Place it in this directory or reference it by path in your tests.

### Creating a Test PDF

You can create a simple test PDF using:

1. **Online tools**: Use any PDF generator
2. **Python script**: Use libraries like `reportlab` or `fpdf`
3. **Existing PDF**: Use any academic paper or document

### Test PDF Requirements

- Should be 5-20 pages for realistic testing
- Should contain actual text (not just images)
- Can be any language (English, Hindi, Marathi)

### Example Test PDF Creation (Python)

```python
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

def create_test_pdf(filename, pages=5):
    c = canvas.Canvas(filename, pagesize=letter)
    for i in range(pages):
        c.drawString(100, 750, f"Page {i+1}")
        c.drawString(100, 700, "This is test content for PDF extraction.")
        c.drawString(100, 650, "The PDF study automation system will extract this text.")
        c.showPage()
    c.save()

create_test_pdf("test_sample.pdf", pages=5)
```

### Using in Tests

```python
def test_with_sample_pdf():
    pdf_path = "tests/sample.pdf"  # or absolute path
    text = extract_text_from_pdf(pdf_path)
    assert len(text) > 0
```

---

**Note**: The test suite includes unit tests that don't require actual PDF files. Integration tests would need real PDFs.

