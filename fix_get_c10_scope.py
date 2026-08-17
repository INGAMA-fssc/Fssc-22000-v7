import sys

with open('index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_logic = """
      let has10_5 = false;
      let c10_data = {};
      let qTargetKey1310_5 = String(currentTrazLote || '').trim();
      if (window.LOT_MAP && window.LOT_MAP[qTargetKey1310_5]) {
          qTargetKey1310_5 = window.LOT_MAP[qTargetKey1310_5];
      }
      if (window.AGGREGATES_BY_TAB_GENERATED && window.AGGREGATES_BY_TAB_GENERATED[qTargetKey1310_5] && window.AGGREGATES_BY_TAB_GENERATED[qTargetKey1310_5]['RC.CC.10']) {
          has10_5 = true;
          c10_data = window.AGGREGATES_BY_TAB_GENERATED[qTargetKey1310_5]['RC.CC.10'].controles || {};
      }
      const get_c10 = (key, fallback) => (c10_data[key] && c10_data[key].valor) ? c10_data[key].valor : fallback;
"""

# Insert right after `const t5 = lotData.rc_tr_05 || {};` inside the `else if (currentTrazTab === 5)` block
for i, line in enumerate(lines):
    if "const t5 = lotData.rc_tr_05 || {};" in line and lines[i-2].strip() == "} else if (currentTrazTab === 5) {":
        lines.insert(i + 1, new_logic)
        break

with open('index.html', 'w', encoding='utf-8') as f:
    f.writelines(lines)
print("Injected get_c10 logic")
