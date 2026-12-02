with open("static/index.html", "r", encoding="utf-8") as f:
    text = f.read()

pos = text.find('id="phoneAppModal"')
if pos != -1:
    end = text.find('</div>\n</div>\n\n  <!-- ====', pos)
    if end == -1: end = pos + 3000
    print(text[pos:end])
