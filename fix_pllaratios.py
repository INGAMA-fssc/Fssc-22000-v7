import codecs

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix the getFilteredTotal calls that use pllaRatios
content = content.replace(
    '(isMedium ? (pllaRatios[rx.plla]?.medium||0) : (pllaRatios[rx.plla]?.midget||0))',
    '1'
)

# Fix the ratio assignments in PD.11 and PD.12
content = content.replace(
    '(pllaRatios[r.plla]?.medium || 0) : (pllaRatios[r.plla]?.midget || 0)',
    '1 : 1'
)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("pllaRatios error fixed.")
