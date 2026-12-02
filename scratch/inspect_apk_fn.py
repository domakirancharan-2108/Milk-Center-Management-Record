with open("static/app.js", "r", encoding="utf-8") as f:
    text = f.read()

pos = text.find('function downloadAndroidApk')
if pos != -1:
    print(text[pos-100:pos+1500])
