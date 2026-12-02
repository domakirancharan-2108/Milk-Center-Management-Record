with open("static/index.html", "r", encoding="utf-8") as f:
    text = f.read()

pos = text.find('id="phoneAppModal"')
if pos != -1:
    print(text[pos:pos+2500])
