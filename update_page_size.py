import sys
import codecs
import re

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the MSO Styles definition to use WordSection1 and ensure size is parsed properly
target_css = r'''    const isLandscape = \(currentTrazTab === 1\);
    const sectionClass = isLandscape \? "SectionLandscape" : "SectionPortrait";
    
    // Estilos MSO para Word \(Control de página, márgenes y sin espacios en párrafos\)
    const msoStyles = `
    <style>
        @page SectionPortrait {
            size: 8.5in 13.0in; /\* Oficio 8.5x13 \*/
            margin: 0.5in 0.5in 0.5in 0.5in;
            mso-header-margin: 0.5in;
            mso-footer-margin: 0.5in;
            mso-paper-source: 0;
        }
        @page SectionLandscape {
            size: 13.0in 8.5in; /\* Oficio Horizontal \*/
            margin: 0.5in 0.5in 0.5in 0.5in;
            mso-header-margin: 0.5in;
            mso-footer-margin: 0.5in;
            mso-page-orientation: landscape;
        }
        div\.SectionPortrait { page: SectionPortrait; }
        div\.SectionLandscape { page: SectionLandscape; }'''

replacement_css = '''    const isLandscape = (currentTrazTab === 1);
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
        div.WordSection1 { page: WordSection1; }'''

content = re.sub(target_css, replacement_css, content)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print('Word page size logic updated.')
