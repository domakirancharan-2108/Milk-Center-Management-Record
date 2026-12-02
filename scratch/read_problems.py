with open("android_app/build/reports/problems/problems-report.html", "r", encoding="utf-8", errors="ignore") as f:
    text = f.read()

import re
matches = re.findall(r'<div class="problem-summary"[^>]*>(.*?)</div>', text, re.DOTALL)
if not matches:
    matches = re.findall(r'<p[^>]*>(.*?)</p>', text, re.DOTALL)
for m in matches[:10]:
    print(m.strip())
