import sys, os, codecs, re
sys.stdout = codecs.getwriter('utf-8')(sys.stdout.detach())

# 1. Manually defined ordered lots based on RC.CC.01 tabs
ordered_lots = [
    'RG 01-CV', 'RG 02-CV', 'BSI 01-26', 'DA 01-CV', 'AA 01-26', 'AA 02-26', 'RG 03-CV', 'RG 04-CV', 'FV 01-CV',
    'DA 02 - CV', 'RE 01 - CV', 'BSI 02 - 26', 'BSI 03 - 26', 'BSI 04- 26', 'BSI 05 - 26', 'RG 05 - CV',
    'DA 03 - CV', 'DA 04 - CV', 'DA 05 - CV', 'AA 03 - 26', 'DA 06 - CV', 'RG 06 - CV', 'MB 01 - CV',
    'BSI 06 - 26', 'AA 08 - 26', 'Copia de AA 08 - 26'
]

# 2. Anchors found from date matching
anchors = {
    'RG 02-CV': (1, 2),
    'BSI 01-26': (5, 6),
    'DA 01-CV': (7, 10),
    'AA 02-26': (14, 15),
    'RG 03-CV': (17, 19),
    'RG 04-CV': (21, 22),
    'DA 02 - CV': (27, 29),
    'RE 01 - CV': (31, 35),
    'BSI 02 - 26': (36, 37),
    'BSI 03 - 26': (38, 42),
    'BSI 04- 26': (43, 46),
    'BSI 05 - 26': (53, 56),
    'RG 05 - CV': (58, 60),
    'DA 03 - CV': (62, 65),
    'DA 04 - CV': (67, 70),
    'DA 05 - CV': (72, 76),
    'AA 03 - 26': (78, 81),
    'DA 06 - CV': (86, 89),
    'RG 06 - CV': (91, 92),
    'BSI 06 - 26': (93, 95), # wait MB 01 - CV is before BSI 06? Yes, lot 23 and 24.
    'MB 01 - CV': (97, 99),
    'AA 08 - 26': (101, 101),
    'Copia de AA 08 - 26': (102, 161), # up to 161
}

# 3. Create the final mapping, ensuring no gaps and sequential order
final_mapping = {}

last_end = 0
for lot in ordered_lots:
    if lot in anchors:
        start, end = anchors[lot]
        # If there's a gap between the last end and this start, give it to the previous lot?
        # Actually, let's just use the starts.
        if start > last_end + 1:
            start_val = last_end + 1
        else:
            start_val = start
            
        final_mapping[lot] = [start_val, end]
        last_end = end
    else:
        # Lot is missing an anchor.
        # It will just be squeezed into the gap or take 0 tabs.
        final_mapping[lot] = [last_end + 1, last_end]

# Post process to ensure every tab from 1 to 161 is covered
# Expand ends to cover gaps to the next start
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
