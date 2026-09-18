import sys
import codecs

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

start = -1
end = -1
for i, line in enumerate(lines):
    if 'const isLandscape = (currentTrazTab === 1);' in line:
        start = i
    if 'div.SectionLandscape { page: SectionLandscape; }' in line:
        end = i
        break

if start != -1 and end != -1:
    new_lines = '''    const isLandscape = (currentTrazTab === 1);
    const sectionClass = "WordSection1";
    
    // Estilos MSO para Word (Control de página, márgenes y sin espacios en párrafos)
    const msoStyles = `
    <style>
        @page WordSection1 {
            size: ${isLandscape ? '13.0in 8.5in' : '8.5in 13.0in'};
            margin: 0.5in 0.5in 0.5in 0.5in;
            mso-header-margin: 0.5in;
            mso-footer-margin: 0.5in;
            mso-paper-source: 0;
            ${isLandscape ? 'mso-page-orientation: landscape;' : ''}
        }
        div.WordSection1 { page: WordSection1; }\n'''
    
    lines[start:end+1] = [new_lines]
    
    with codecs.open('index.html', 'w', encoding='utf-8') as f:
        f.writelines(lines)
    print('Replaced by slicing.')
else:
    print('Could not find start or end.', start, end)
