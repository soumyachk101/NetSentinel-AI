import os

skip = {'.git', '__pycache__', '.playwright-mcp', '.claude', 'node_modules', '.venv', '.pytest_cache', '_sc.py', '_syntax_check.py', '_check_indent.py'}
bad = []
for root, dirs, files in os.walk('.'):
 dirs[:] = [d for d in dirs if d not in skip]
 for f in files:
 if f.endswith('.py'):
 path = os.path.join(root, f)
 with open(path, 'rb') as fh:
 lines = fh.readlines()
 if len(lines) > 0:
 first_space = len(lines[0]) - len(lines[0].lstrip())
 if first_space == 1:
 bad.append(path)

print(str(len(bad)) + ' files with 1-space indentation')
for p in sorted(bad):
 print(' ' + p)
