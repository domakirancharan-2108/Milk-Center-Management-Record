with open("static/index.html", "r", encoding="utf-8") as f:
    text = f.read()

pos = text.find('Option 2: Download Android APK')
if pos != -1:
    print(text[pos:pos+1500])
