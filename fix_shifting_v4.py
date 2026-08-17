import re

with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# TR.04
old_1 = r'''      let qTargetKey1310 = String(currentTrazLote || '').trim();
      if (window.LOT_MAP && window.LOT_MAP[qTargetKey1310]) {
          qTargetKey1310 = window.LOT_MAP[qTargetKey1310];
      }
      let has10 = false;
      if (window.AGGREGATES_BY_TAB_GENERATED && window.AGGREGATES_BY_TAB_GENERATED[qTargetKey1310] && window.AGGREGATES_BY_TAB_GENERATED[qTargetKey1310]['RC.CC.10']) {
          const rc10 = window.AGGREGATES_BY_TAB_GENERATED[qTargetKey1310]['RC.CC.10'].controles;
          if (rc10 && rc10['Condic. Limpieza'] && rc10['Condic. Limpieza'].valor) {
              has10 = true;
          }
      }
      let has13 = false;
      if (window.PRODUCCION_AGGREGATES_GENERATED && window.PRODUCCION_AGGREGATES_GENERATED['RC.PD.13'] && window.PRODUCCION_AGGREGATES_GENERATED['RC.PD.13'].byTab) {
          if (window.PRODUCCION_AGGREGATES_GENERATED['RC.PD.13'].byTab[qTargetKey1310]) {
              has13 = true;
          }
      }'''

new_1 = r'''      let qTargetKey1310 = String(currentTrazLote || '').trim();
      if (window.LOT_MAP && window.LOT_MAP[qTargetKey1310]) {
          qTargetKey1310 = window.LOT_MAP[qTargetKey1310];
      }
      let has10 = false;
      if (window.AGGREGATES_BY_TAB_GENERATED && window.AGGREGATES_BY_TAB_GENERATED[qTargetKey1310] && window.AGGREGATES_BY_TAB_GENERATED[qTargetKey1310]['RC.CC.10']) {
          has10 = true;
      }
      let has13 = false;
      if (window.PRODUCCION_AGGREGATES_GENERATED && window.PRODUCCION_AGGREGATES_GENERATED['RC.PD.13'] && window.PRODUCCION_AGGREGATES_GENERATED['RC.PD.13'].byTab) {
          if (window.PRODUCCION_AGGREGATES_GENERATED['RC.PD.13'].byTab[qTargetKey1310]) {
              has13 = true;
          }
      }
      console.log(`[TR.04 Logic] Lote: ${qTargetKey1310}, has13: ${has13}, has10: ${has10}`);'''


# TR.05
old_2 = r'''      let qTargetKey1310_5 = String(currentTrazLote || '').trim();
      if (window.LOT_MAP && window.LOT_MAP[qTargetKey1310_5]) {
          qTargetKey1310_5 = window.LOT_MAP[qTargetKey1310_5];
      }
      let has10_5 = false;
      if (window.AGGREGATES_BY_TAB_GENERATED && window.AGGREGATES_BY_TAB_GENERATED[qTargetKey1310_5] && window.AGGREGATES_BY_TAB_GENERATED[qTargetKey1310_5]['RC.CC.10']) {
          const rc10 = window.AGGREGATES_BY_TAB_GENERATED[qTargetKey1310_5]['RC.CC.10'].controles;
          if (rc10 && rc10['Condic. Limpieza'] && rc10['Condic. Limpieza'].valor) {
              has10_5 = true;
          }
      }
      let has13_5 = false;
      if (window.PRODUCCION_AGGREGATES_GENERATED && window.PRODUCCION_AGGREGATES_GENERATED['RC.PD.13'] && window.PRODUCCION_AGGREGATES_GENERATED['RC.PD.13'].byTab) {
          if (window.PRODUCCION_AGGREGATES_GENERATED['RC.PD.13'].byTab[qTargetKey1310_5]) {
              has13_5 = true;
          }
      }'''

new_2 = r'''      let qTargetKey1310_5 = String(currentTrazLote || '').trim();
      if (window.LOT_MAP && window.LOT_MAP[qTargetKey1310_5]) {
          qTargetKey1310_5 = window.LOT_MAP[qTargetKey1310_5];
      }
      let has10_5 = false;
      if (window.AGGREGATES_BY_TAB_GENERATED && window.AGGREGATES_BY_TAB_GENERATED[qTargetKey1310_5] && window.AGGREGATES_BY_TAB_GENERATED[qTargetKey1310_5]['RC.CC.10']) {
          has10_5 = true;
      }
      let has13_5 = false;
      if (window.PRODUCCION_AGGREGATES_GENERATED && window.PRODUCCION_AGGREGATES_GENERATED['RC.PD.13'] && window.PRODUCCION_AGGREGATES_GENERATED['RC.PD.13'].byTab) {
          if (window.PRODUCCION_AGGREGATES_GENERATED['RC.PD.13'].byTab[qTargetKey1310_5]) {
              has13_5 = true;
          }
      }'''

content = content.replace(old_1, new_1)
content = content.replace(old_2, new_2)

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print("Updated successfully")
