with open("android_app/build/reports/problems/problems-report.html", "r", encoding="utf-8", errors="ignore") as f:
    text = f.read()
print(text[:1500])
