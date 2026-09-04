#!/usr/bin/env python3
"""Fix indentation in all Python files where every line has 1-space leading indent."""
import os

skip = {'.git', '__pycache__', '.playwright-mcp', '.claude', 'node_modules', '.venv', '.pytest_cache', '_sc.py', '_syntax_check.py', '_check_indent.py', 'fix_indent.py'}

def fix_indent(content):
 lines = content.split('\n')
 fixed = []
 for line in lines:
 stripped = line.lstrip(' ')
 if stripped == '':
 fixed.append('')
 else:
 orig_spaces = len(line) - len(stripped)
 proper_spaces = orig_spaces * 4
 fixed.append(' ' * proper_spaces + stripped)
 return '\n'.join(fixed)

fixed_count = 0
for root, dirs, files in os.walk('.'):
 dirs[:] = [d for d in dirs if d not in skip]
 for f in files:
 if f.endswith('.py'):
 path = os.path.join(root, f)
 with open(path, 'rb') as fh:
 content = fh.read().decode('utf-8', errors='replace')
 lines = content.split('\n')
 if len(lines) > 0 and all(len(l) - len(l.lstrip(' ')) <= 1 for l in lines if l.strip()):
 fixed = fix_indent(content)
 with open(path, 'w') as fh:
 fh.write(fixed)
 fixed_count += 1
 print('Fixed: ' + path)

print('\nFixed ' + str(fixed_count) + ' files')
