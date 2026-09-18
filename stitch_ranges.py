import sys, os, codecs, re

# Manually verified first 8 lots (Tabs 1 to 55)
verified_mapping = {
    'RG 01-CV': [1, 8],
    'RG 02-CV': [9, 14],
    'BSI 01-26': [15, 21],
    'DA 01-CV': [22, 28],
    'AA 01-26': [29, 34],
    'AA 02-26': [35, 40],
    'RG 03-CV': [41, 46],
    'RG 04-CV': [47, 55],
}

# The remaining lots in order
remaining_lots = [
    'FV 01-CV', 'DA 02 - CV', 'RE 01 - CV', 'BSI 02 - 26', 'BSI 03 - 26', 'BSI 04- 26', 'BSI 05 - 26', 'RG 05 - CV',
    'DA 03 - CV', 'DA 04 - CV', 'DA 05 - CV', 'AA 03 - 26', 'DA 06 - CV', 'RG 06 - CV', 'MB 01 - CV',
    'BSI 06 - 26', 'AA 08 - 26', 'Copia de AA 08 - 26'
]

# Anchors from date matching that are > 55
anchors = {
    'RG 05 - CV': [58, 60],
    'DA 03 - CV': [62, 65],
    'DA 04 - CV': [67, 70],
    'DA 05 - CV': [72, 76],
    'AA 03 - 26': [78, 81],
    'DA 06 - CV': [86, 89],
    'RG 06 - CV': [91, 92],
    'MB 01 - CV': [97, 99],
    'BSI 06 - 26': [93, 95], # Wait MB 01 CV is 97-99 but ordered BEFORE BSI 06 in the list. Wait, BSI 06 is 93-95.
    'AA 08 - 26': [101, 101],
    'Copia de AA 08 - 26': [102, 161],
}

# Fix order of BSI 06 and MB 01
if 'BSI 06 - 26' in remaining_lots and 'MB 01 - CV' in remaining_lots:
    remaining_lots.remove('MB 01 - CV')
    idx = remaining_lots.index('BSI 06 - 26')
    remaining_lots.insert(idx + 1, 'MB 01 - CV')

final_mapping = dict(verified_mapping)

last_end = 55
for lot in remaining_lots:
    if lot in anchors:
        start, end = anchors[lot]
        if start > last_end + 1:
            start_val = last_end + 1
        else:
            start_val = start
            
        final_mapping[lot] = [start_val, end]
        last_end = end
    else:
        final_mapping[lot] = [last_end + 1, last_end]

lot_keys = list(final_mapping.keys())
for i in range(len(lot_keys) - 1):
    curr = lot_keys[i]
    nxt = lot_keys[i+1]
    if final_mapping[curr][1] < final_mapping[nxt][0] - 1:
        final_mapping[curr][1] = final_mapping[nxt][0] - 1

final_mapping[lot_keys[-1]][1] = 161

# Print the resulting RANGOS_PLANILLAS_LOTES
print("RANGOS_PLANILLAS_LOTES = {")
for lot, (start, end) in final_mapping.items():
    if start <= end:
        print(f"    '{lot.replace(' - ', '-').replace('- ', '-').replace(' -', '-')}': ({start}, {end}),")
print("}")
