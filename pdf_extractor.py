from pypdf import PdfReader
import os

# Map each PDF file to its source URL
PDF_SOURCES = {
    'student_handbook.pdf': 'https://www.everettsd.org/students/student-handbook',
    'athletic_handbook.pdf': 'https://www.everettsd.org/athletics',
    'athletics.pdf': 'https://www.everettsd.org/athletics',
    'guidance_for_families.pdf': 'https://www.everettsd.org/special-services/guidance-for-families',
    'international_baccalaureate_ib.pdf': 'https://www.everettsd.org/choice-programs/international-baccalaureate-ib',
    'transportation.pdf': 'https://www.everettsd.org/transportation',
    'safety_security.pdf': 'https://www.everettsd.org/safety-security',
    'school_calendar.pdf': 'https://docushare.everett.k12.wa.us/docushare/dsweb/Get/Document-147280/2026-27%20At-A-Glance%20Student%20Calendar%20Pending%20Approval%20ENGLISH%20(3).pdf',
    'meal_application.pdf': 'https://www.everettsd.org/food-nutrition-services/child-nutrition-eligibility-and-education-benefit-application',
    'EPS-HS Course Catalog Book Document 2026-27.pdf': 'https://docushare.everett.k12.wa.us/docushare/dsweb/Get/Document-122713/EPS-HS%20Course%20Catalog%20Book%20Document%202026-27.pdf',
    'middle_school_course_catalog_2026_2027.pdf': 'https://www.everettsd.org/middle-school-course-catalog',
}

os.makedirs('data/raw', exist_ok=True)

for filename, source_url in PDF_SOURCES.items():
    pdf_path = f'data/pdfs/{filename}'
    if not os.path.exists(pdf_path):
        print(f'Skipping {filename} — not found')
        continue
    try:
        reader = PdfReader(pdf_path)
        full_text = ''
        for i, page in enumerate(reader.pages):
            text = page.extract_text()
            if text: full_text += text + '\n'
        page_name = filename.replace('.pdf','')
        if filename == 'EPS-HS Course Catalog Book Document 2026-27.pdf':
            page_name = 'high_school_course_catalog_2026_2027'
        out_path = f'data/raw/{page_name}.txt'
        with open(out_path,'w',encoding='utf-8') as f:
            f.write(f'SOURCE URL: {source_url}\n')
            f.write(f'PAGE NAME: {page_name}\n')
            f.write('='*50 + '\n')
            f.write(full_text)
        print(f'Extracted {filename}: {len(full_text)} chars, {len(reader.pages)} pages')
    except Exception as e:
        print(f'Error on {filename}: {e}')
print('All PDFs extracted!')