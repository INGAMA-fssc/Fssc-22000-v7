import sys

file = 'index.html'
with open(file, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update the logo
old_logo = """<td style="width:25%; border:1px solid #000; text-align:center; padding:4px;">
                  <div style="font-size:11px; font-weight:bold; margin-bottom:4px; color:#475569;">BENEFICIADORA</div>
                  <div style="display:flex; justify-content:center; align-items:center; gap:8px;">
                      <div style="width:30px; height:30px; border-radius:50%; background:#1e3a8a; color:#fff; display:flex; align-items:center; justify-content:center; font-weight:bold; font-size:18px;">G</div>
                      <div style="font-size:13px; font-weight:bold; color:#1e3a8a; font-family:sans-serif;">INGAMA</div>
                  </div>
              </td>"""
new_logo = """<td style="width:25%; border:1px solid #000; text-align:center; padding:4px;">
                      <div style="font-size:11px; font-weight:bold; margin-bottom:4px; color:#475569;">BENEFICIADORA</div>
                      <div style="position:relative; display:inline-block; font-family:Arial, sans-serif; font-weight:900; line-height:1; margin-bottom:2px;">
                          <span style="font-size:38px; color:#0f172a; letter-spacing:-2px;">G</span>
                          <span style="position:absolute; top:3px; left:50%; transform:translateX(-50%); font-size:32px; color:#dc2626; z-index:2;">I</span>
                      </div>
                      <div style="font-size:16px; font-weight:bold; letter-spacing:1px; color:#475569;">INGAMA</div>
                  </td>"""
content = content.replace(old_logo, new_logo)

# 2. Update the button text
content = content.replace('RC.TR.05 - Despacho', 'RC.TR.05 - Comercialización')

# 3. Prevent CONV. 01 from wrapping
old_td = '<td style="border:1px solid #000; padding:4px; color:#2563eb; width:15%;">${loteTraz}</td>'
new_td = '<td style="border:1px solid #000; padding:4px; color:#2563eb; width:15%; white-space:nowrap;">${loteTraz}</td>'
content = content.replace(old_td, new_td)

with open(file, 'w', encoding='utf-8') as f:
    f.write(content)
