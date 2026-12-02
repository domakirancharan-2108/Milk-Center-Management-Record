with open("static/index.html", "r", encoding="utf-8") as f:
    text = f.read()

pos = text.find('reopenSessionModal')
if pos != -1:
    print(text[pos-50:pos+1500])
else:
    pos2 = text.find('reopenCurrentSession')
    print("Found reopenCurrentSession at:", pos2)
    print(text[pos2-100:pos2+1000])
