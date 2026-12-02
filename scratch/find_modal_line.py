with open("static/index.html", "r", encoding="utf-8") as f:
    lines = f.readlines()

for idx, l in enumerate(lines):
    if 'id="phoneAppModal"' in l:
        print("phoneAppModal starts at line:", idx+1)
        for j in range(idx, min(idx+90, len(lines))):
            if j > idx and 'id=' in lines[j] and 'Modal' in lines[j]:
                print("next modal at line:", j+1, lines[j].strip())
                break
            print(f"{j+1}: {lines[j]}", end='')
        break
