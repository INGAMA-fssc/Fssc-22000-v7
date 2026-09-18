import codecs
import re

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Add a function to sum the filtered KGs
logic_addition = """
  function getFilteredTotal(filteredRows, defaultTotalStr) {
    if (isMedium) {
      const sum = filteredRows.reduce((acc, r) => acc + (r.medium_kg || 0), 0);
      return sum > 0 ? sum.toLocaleString('en-US') : defaultTotalStr;
    }
    if (isMidget) {
      const sum = filteredRows.reduce((acc, r) => acc + (r.midget_kg || 0), 0);
      return sum > 0 ? sum.toLocaleString('en-US') : defaultTotalStr;
    }
    return defaultTotalStr;
  }
"""

# Find where filterPllas ends and inject getFilteredTotal
pattern = r'(function filterPllas\(rowsArr\) \{[^\}]+\})'
match = re.search(pattern, content)
if match:
    content = content[:match.end()] + "\n" + logic_addition + content[match.end():]

# Now replace the tot07, tA, tB, tot09, tot10, tot11, tot12 definitions
content = re.sub(
    r'const tot07 = pd07\.tabla_total \? \[pd07\.tabla_total\.fecha, pd07\.tabla_total\.plla, pd07\.tabla_total\.kg\] : null;',
    r"const tot07 = pd07.tabla_total ? [pd07.tabla_total.fecha, pd07.tabla_total.plla, (isMedium||isMidget) ? getFilteredTotal(filtered07, pd07.tabla_total.kg) : pd07.tabla_total.kg] : null;",
    content
)

content = re.sub(
    r'const tA = pd08\.tabla_quebrado_total \? \[pd08\.tabla_quebrado_total\.fecha, pd08\.tabla_quebrado_total\.plla, pd08\.tabla_quebrado_total\.kg_sancochada\] : null;',
    r"const tA = pd08.tabla_quebrado_total ? [pd08.tabla_quebrado_total.fecha, pd08.tabla_quebrado_total.plla, (isMedium||isMidget) ? getFilteredTotal(filtered08a, pd08.tabla_quebrado_total.kg_sancochada) : pd08.tabla_quebrado_total.kg_sancochada] : null;",
    content
)

content = re.sub(
    r'const tB = pd08\.tabla_clasificada_total \? \[pd08\.tabla_clasificada_total\.fecha, pd08\.tabla_clasificada_total\.plla, pd08\.tabla_clasificada_total\.kg_clasificada\] : null;',
    r"const tB = pd08.tabla_clasificada_total ? [pd08.tabla_clasificada_total.fecha, pd08.tabla_clasificada_total.plla, (isMedium||isMidget) ? getFilteredTotal(filtered08b, pd08.tabla_clasificada_total.kg_clasificada) : pd08.tabla_clasificada_total.kg_clasificada] : null;",
    content
)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
