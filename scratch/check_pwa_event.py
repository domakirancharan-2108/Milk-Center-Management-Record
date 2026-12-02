with open("static/app.js", "r", encoding="utf-8") as f:
    text = f.read()

pos = text.find('beforeinstallprompt')
if pos != -1:
    print(text[pos-100:pos+500])
else:
    print('beforeinstallprompt NOT FOUND in static/app.js!')
