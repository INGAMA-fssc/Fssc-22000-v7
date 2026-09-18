import codecs

map_code = """
window.LOT_MAP = {
  "CONV. 01": "RG 01-CV", "CONV.01": "RG 01-CV", "CONV. 1": "RG 01-CV",
  "CONV. 02": "RG 02-CV", "CONV.02": "RG 02-CV", "CONV. 2": "RG 02-CV",
  "CONV. 03": "DA 01-CV", "CONV.03": "DA 01-CV", "CONV. 3": "DA 01-CV",
  "CONV. 04": "RG 03-CV", "CONV.04": "RG 03-CV", "CONV. 4": "RG 03-CV",
  "CONV. 05": "RG 04-CV", "CONV.05": "RG 04-CV", "CONV. 5": "RG 04-CV",
  "CONV. 06": "FV 01-CV", "CONV.06": "FV 01-CV", "CONV. 6": "FV 01-CV",
  "CONV. 07": "DA 02-CV", "CONV.07": "DA 02-CV", "CONV. 7": "DA 02-CV",
  "CONV. 08": "RE 01-CV", "CONV.08": "RE 01-CV", "CONV. 8": "RE 01-CV",
  "CONV. 09": "DA 03-CV", "CONV.09": "DA 03-CV", "CONV. 9": "DA 03-CV",
  "CONV. 10": "DA 04-CV", "CONV.10": "DA 04-CV",
  "CONV. 11": "RG 05-CV", "CONV.11": "RG 05-CV",
  "CONV. 12": "DA 05-CV", "CONV.12": "DA 05-CV",
  "ORG. 01": "AA 01-26", "ORG.01": "AA 01-26", "ORG. 1": "AA 01-26",
  "ORG. 02": "AA 02-26", "ORG.02": "AA 02-26", "ORG. 2": "AA 02-26",
  "ORG. 03": "BSI 01-26", "ORG.03": "BSI 01-26", "ORG. 3": "BSI 01-26",
  "ORG. 04": "AA 03-26", "ORG.04": "AA 03-26", "ORG. 4": "AA 03-26",
  "ORG. 05": "BSI 02-26", "ORG.05": "BSI 02-26", "ORG. 5": "BSI 02-26",
  "ORG. 06": "BSI 03-26", "ORG.06": "BSI 03-26", "ORG. 6": "BSI 03-26",
  "ORG. 07": "BSI 04-26", "ORG.07": "BSI 04-26", "ORG. 7": "BSI 04-26",
  "ORG. 08": "BSI 05-26", "ORG.08": "BSI 05-26", "ORG. 8": "BSI 05-26"
};
"""

with codecs.open('backend/src/core/memoria_calculos/mapeo_trazabilidad_lotes.js', 'a', 'utf-8') as f:
    f.write(map_code)
