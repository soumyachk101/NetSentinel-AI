import os

skip = {'.git', '__pycache__', '.playwright-mcp', '.claude', 'node_modules', '.venv', '.pytest_cache'}
tab_files = []
space1_files = []
ok_files = []
for root, dirs, files in os.walk('.'):
 dirs[:] = [d for d in dirs if d not in skip]
 for f in files:
 if f.endswith('.py'):
 path = os.path.join(root, f)
 with open(path, 'rb') as fh:
 data = fh.read()
 if b'\t' in data:
 tab_files.append(path)
 else:
 lines = data.split(b'\n')
 spaces = []
 for line in lines:
 if line.strip():
 s = len(line) - len(line.lstrip(b' '))
 spaces.append(s)
 if spaces and max(spaces) <= 1 and any(spaces):
 space1_files.append(path)
 elif spaces:
 ok_files.append(path)

print(str(len(tab_files)) + ' files with TABs:')
for p in sorted(tab_files):
 print(' TAB: ' + p)
print('')
print(str(len(space1_files)) + ' files with 1-space indent:')
for p in sorted(space1_files):
 print(' SPC: ' + p)
print('')
print(str(len(ok_files)) + ' files OK')
