import os
import re

os.makedirs('data/clean', exist_ok=True)

NOISE = ['skip to main','cookie','javascript','sign in',
        'facebook','twitter','instagram','powered by',
        'copyright','all rights reserved']


CALENDAR_DATE = re.compile(
    r'\b(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|'
    r'Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|'
    r'Dec(?:ember)?)\s+\d{1,2}(?:-\d{1,2})?,?\s+\d{4}\b',
    re.IGNORECASE,
)
CALENDAR_LABEL = re.compile(
    r'\b(break|holiday|labor day|veterans day|new year|martin luther king|'
    r'presidents day|memorial day|juneteenth|graduation|no school|'
    r'early release|non-instructional|school year|last day)\b',
    re.IGNORECASE,
)


def clean_text(text, preserve_calendar=False):
    lines = text.split('\n')
    cleaned = []
    for line in lines:
        line = line.strip()
        if not line: continue # skip empty
        keep_calendar_line = preserve_calendar and (
            CALENDAR_DATE.search(line) or CALENDAR_LABEL.search(line)
        )
        if len(line) < 20 and not line.startswith('AP ') and not keep_calendar_line:
            continue # skip menu items while retaining short calendar dates and labels
        if any(n in line.lower() for n in NOISE): continue
        cleaned.append(line)
    return '\n'.join(cleaned)

for filename in os.listdir('data/raw'):
    if not filename.endswith('.txt'): continue
    with open(f'data/raw/{filename}', 'r', encoding='utf-8') as f:
        raw = f.read()
    clean = clean_text(raw, preserve_calendar=filename == 'school_calendar.txt')
    with open(f'data/clean/{filename}', 'w', encoding='utf-8') as f:
        f.write(clean)
    reduction = round((1 - len(clean)/len(raw)) * 100)
    print(f'{filename}: {reduction}% noise removed')
    
print('All files cleaned!')