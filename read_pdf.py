from pypdf import PdfReader

# Read the PDF
reader = PdfReader('test.pdf')
print(f'Pages in PDF: {len(reader.pages)}')

# Extract text from all pages
full_text = ''
for i, page in enumerate(reader.pages):
    text = page.extract_text()
    if text: # Some pages may be blank
        full_text += f'--- Page {i+1} ---\n'
        full_text += text + '\n'

print(f'Extracted {len(full_text)} characters')
print('\nFirst 500 characters:')
print(full_text[:500])
# Save to file
with open('data/raw/test_handbook.txt','w', encoding='utf-8') as f:
    f.write('SOURCE URL: everettsd.org/handbook\n')
    f.write('PAGE NAME: student_handbook\n')
    f.write('='*50 + '\n')
    f.write(full_text)
print('Saved to data/raw/test_handbook.txt')