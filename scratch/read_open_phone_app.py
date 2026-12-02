with open("static/app.js", "r", encoding="utf-8") as f:
    text = f.read()

pos = text.find('async function openPhoneAppModal')
if pos != -1:
    print(text[pos:pos+1500])
