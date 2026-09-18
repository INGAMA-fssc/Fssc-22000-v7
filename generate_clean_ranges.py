anchors = {
    'RG 01-CV': [0, 0],
    'RG 02-CV': [1, 2],
    'BSI 01-26': [5, 6],
    'DA 01-CV': [7, 10],
    'AA 01-26': [11, 13],
    'AA 02-26': [14, 15],
    'RG 03-CV': [17, 19],
    'RG 04-CV': [21, 22],
    'FV 01-CV': [23, 26],
    'DA 02-CV': [27, 29],
    'RE 01-CV': [31, 35],
    'BSI 02-26': [36, 37],
    'BSI 03-26': [38, 42],
    'BSI 04-26': [43, 46],
    'BSI 05-26': [53, 56],
    'RG 05-CV': [58, 60],
    'DA 03-CV': [62, 65],
    'DA 04-CV': [67, 70],
    'DA 05-CV': [72, 76],
    'AA 03-26': [78, 81],
    'DA 06-CV': [86, 89],
    'RG 06-CV': [91, 92],
    'BSI 06-26': [93, 95],
    'MB 01-CV': [97, 99],
    'AA 08-26': [101, 101],
    'Copia de AA 08-26': [102, 161],
}

last_end = 0
for lot in anchors:
    if anchors[lot][0] > last_end + 1:
        anchors[lot][0] = last_end + 1
    last_end = anchors[lot][1]

keys = list(anchors.keys())
for i in range(len(keys) - 1):
    curr, nxt = keys[i], keys[i+1]
    if anchors[curr][1] < anchors[nxt][0] - 1:
        anchors[curr][1] = anchors[nxt][0] - 1

anchors[keys[-1]][1] = 161

print('RANGOS_PLANILLAS_LOTES = {')
for lot in anchors:
    print(f"    '{lot}': ({anchors[lot][0]}, {anchors[lot][1]}),")
print('}')
