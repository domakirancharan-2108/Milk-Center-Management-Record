with open('otp_service.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = []
i = 0
while i < len(lines):
    line = lines[i]
    if 'print(f"[OTP Service] Email Content:' in line:
        new_lines.append('            print(f"[OTP Service] Email Content: {text_body}")\n')
        if i + 1 < len(lines) and '{text_body}")' in lines[i+1]:
            i += 2
            continue
        i += 1
        continue
    new_lines.append(line)
    i += 1

with open('otp_service.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

import py_compile
py_compile.compile('otp_service.py', doraise=True)
print("SUCCESS: otp_service.py compiled cleanly!")
