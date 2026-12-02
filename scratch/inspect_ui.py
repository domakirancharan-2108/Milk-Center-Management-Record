import re

with open('static/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

modals = re.findall(r'id="([^"]*Modal[^"]*)"', text)
print("Modals found:", modals)

views = re.findall(r'id="([^"]*view[^"]*)"', text)
print("Views found:", views)
