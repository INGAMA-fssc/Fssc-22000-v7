import os
import sys

def apply():
    html_path = "C:/ANTIGRAVITY/INGAMA/INGAMA_Dashboar Oficial.html"
    
    if not os.path.exists(html_path):
        print("Error: HTML file not found.")
        sys.exit(1)
        
    with open(html_path, "r", encoding="utf-8") as f:
        content = f.read()

    # 1. Replace status function and add helpers
    status_target = "function status(v,lim,minMode){ if(minMode) return v<lim*0.82?'fail':v<lim?'warn':'ok'; return v>lim?'fail':v>lim*0.82?'warn':'ok'; }"
    
    helpers_code = """function status(v,lim,minMode){ if(v===null||v===undefined||typeof v!=='number'||isNaN(v)) return 'nd'; if(minMode) return v<lim*0.82?'fail':v<lim?'warn':'ok'; return v>lim?'fail':v>lim*0.82?'warn':'ok'; }

function getLotsForRegister(code) {
  const lots = [];
  const cleanCode = String(code || "").trim().toUpperCase();
  
  if (cleanCode.startsWith("RC.CC") || cleanCode.startsWith("BSI") || cleanCode.startsWith("DA") || cleanCode.startsWith("AA") || cleanCode.startsWith("FV") || cleanCode.startsWith("RE")) {
    if (window.AGGREGATES_BY_TAB_GENERATED) {
      Object.keys(window.AGGREGATES_BY_TAB_GENERATED).forEach(lotName => {
        const lotData = window.AGGREGATES_BY_TAB_GENERATED[lotName];
        if (lotData && lotData[cleanCode]) {
          const samples = lotData[cleanCode].muestras || 0;
          if (samples > 0) {
            lots.push(lotName);
          }
        }
      });
    }
  } else if (cleanCode.startsWith("RC.PD")) {
    if (window.PRODUCCION_AGGREGATES_GENERATED && window.PRODUCCION_AGGREGATES_GENERATED[cleanCode]) {
      const sheetData = window.PRODUCCION_AGGREGATES_GENERATED[cleanCode];
      if (sheetData && sheetData.byTab) {
        Object.keys(sheetData.byTab).forEach(lotName => {
          const tabData = sheetData.byTab[lotName];
          if (tabData && tabData.metrics) {
            const hasMetrics = Object.values(tabData.metrics).some(v => v !== null && v !== undefined);
            if (hasMetrics) {
              lots.push(lotName);
            }
          }
        });
      }
    }
  }
  
  const REFERENCE_ORDER = [
    "RG 01-CV", "RG 02-CV", "BSI 01-26", "BSI 01", "DA 01-CV", 
    "AA 01-26", "AA 02-26", "RG 03-CV", "AA 03-26", "RG 04-CV", 
    "FV 01-CV", "DA 02-CV", "RE 01-CV", "FV 02-CV", "BSI 02-26", 
    "BSI 03-26", "BSI 04-26", "BSI 05-26", "RG 05-CV"
  ];
  
  lots.sort((a, b) => {
    let idxA = REFERENCE_ORDER.indexOf(a);
    let idxB = REFERENCE_ORDER.indexOf(b);
    if (idxA === -1) idxA = 999;
    if (idxB === -1) idxB = 999;
    return idxA - idxB;
  });
  
  return lots;
}

function formatCell(val, limit, isPercent, minMode) {
  if (val === null || val === undefined || val === '' || isNaN(val)) {
    return { v: '-', ok: true, s: 'nd' };
  }
  const numericVal = parseFloat(val);
  if (isNaN(numericVal)) {
    return { v: val, ok: true, s: 'ok' };
  }
  const valStr = isPercent ? numericVal.toFixed(2) + '%' : numericVal.toLocaleString('es');
  const cellStatus = status(numericVal, limit, minMode);
  return { v: valStr, ok: cellStatus !== 'fail', s: cellStatus };
}

function formatTextCell(val, expected) {
  if (val === null || val === undefined || val === '') {
    return { v: '-', ok: true, s: 'nd' };
  }
  const ok = String(val).trim().toUpperCase() === String(expected).trim().toUpperCase();
  return { v: val, ok: ok, s: ok ? 'ok' : 'fail' };
}"""

    if status_target in content:
        content = content.replace(status_target, helpers_code)
        print("1. Helpers added and status function updated.")
    else:
        print("Error: status_target not found in HTML.")
        sys.exit(1)

    # 2. Update computeSheets function to clear controls if no database aggregate is present,
    # and to aggregate dynamically when TODAS is selected.
    compute_sheets_target = """function computeSheets(tab){
  const targetTab = tab || selectedTab;
  const aggs = getTabAggregates(targetTab);
  return (window.SHEETS||[]).map(s=>{
    const s2=JSON.parse(JSON.stringify(s));
    s2.matchTab=matchTab(s,targetTab);
    const agg=aggs[s.codigo];
    if(agg&&agg.controles){
      s2.controles=s2.controles.map(c=>{
        const ov=agg.controles[c.name];
        if(!ov) return c;
        const c2=Object.assign({},c);
        if(typeof ov.valor==="number"||typeof ov.valor==="string") c2.valor=ov.valor;
        if(Array.isArray(ov.hist)&&ov.hist.length) c2.hist={labels:(Array.isArray(ov.labels)&&ov.labels.length===ov.hist.length)?ov.labels:ov.hist.map((_,i)=>"M"+(i+1)),data:ov.hist};
        return c2;
      });
    }
    return s2;
  });
}"""

    compute_sheets_replacement = """function computeSheets(tab){
  const targetTab = tab || selectedTab;
  if (targetTab === "TODAS") {
    return (window.SHEETS||[]).map(s=>{
      const s2=JSON.parse(JSON.stringify(s));
      s2.matchTab=true;
      s2.controles = s2.controles.map(c => {
        const c2 = Object.assign({}, c);
        let sum = 0;
        let count = 0;
        let allHistData = [];
        let allLabels = [];
        
        if (window.AGGREGATES_BY_TAB_GENERATED) {
          Object.keys(window.AGGREGATES_BY_TAB_GENERATED).forEach(lotName => {
            const lotData = window.AGGREGATES_BY_TAB_GENERATED[lotName];
            if (lotData && lotData[s.codigo]) {
              const ctrlData = lotData[s.codigo].controles;
              if (ctrlData) {
                const ctrlKey = Object.keys(ctrlData).find(k => k.replace(/\s+/g,"").toUpperCase() === c.name.replace(/\s+/g,"").toUpperCase());
                if (ctrlKey) {
                  const val = ctrlData[ctrlKey].valor;
                  if (val !== null && val !== undefined && typeof val === 'number') {
                    sum += val;
                    count++;
                  }
                  const hist = ctrlData[ctrlKey].hist;
                  if (Array.isArray(hist) && hist.length) {
                    allHistData = allHistData.concat(hist);
                    const labels = ctrlData[ctrlKey].labels || [];
                    allLabels = allLabels.concat(labels);
                  }
                }
              }
            }
          });
        }
        
        if (count > 0) {
          c2.valor = sum / count;
        } else {
          c2.valor = null;
        }
        
        if (allHistData.length > 0) {
          c2.hist = { labels: allLabels, data: allHistData };
        } else {
          c2.hist = null;
        }
        return c2;
      });
      return s2;
    });
  }
  
  const aggs = getTabAggregates(targetTab);
  return (window.SHEETS||[]).map(s=>{
    const s2=JSON.parse(JSON.stringify(s));
    s2.matchTab=matchTab(s,targetTab);
    const agg=aggs[s.codigo];
    if(agg&&agg.controles){
      s2.controles=s2.controles.map(c=>{
        const ctrlKey = Object.keys(agg.controles).find(k => k.replace(/\s+/g,"").toUpperCase() === c.name.replace(/\s+/g,"").toUpperCase());
        const ov = ctrlKey ? agg.controles[ctrlKey] : null;
        if(!ov) {
          const c2=Object.assign({},c);
          c2.valor=null;
          c2.hist=null;
          return c2;
        }
        const c2=Object.assign({},c);
        if(typeof ov.valor==="number"||typeof ov.valor==="string") c2.valor=ov.valor;
        if(Array.isArray(ov.hist)&&ov.hist.length) c2.hist={labels:(Array.isArray(ov.labels)&&ov.labels.length===ov.hist.length)?ov.labels:ov.hist.map((_,i)=>"M"+(i+1)),data:ov.hist};
        return c2;
      });
    } else {
      s2.controles=s2.controles.map(c=>{
        const c2=Object.assign({},c);
        c2.valor=null;
        c2.hist=null;
        return c2;
      });
    }
    return s2;
  });
}"""

    # We need to clean any spaces or minor differences to make matching robust
    clean_content = content.replace("\r\n", "\n")
    clean_target = compute_sheets_target.replace("\r\n", "\n")
    if clean_target in clean_content:
        clean_content = clean_content.replace(clean_target, compute_sheets_replacement)
        print("2. computeSheets function updated.")
    else:
        print("Error: compute_sheets_target not found in HTML.")
        # Let's search for a partial match
        sys.exit(1)

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(clean_content)

if __name__ == "__main__":
    apply()
