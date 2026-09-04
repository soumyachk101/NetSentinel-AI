#!/usr/bin/env python3
import ast, os, sys
errors = []
skip = {'.git', '__pycache__', '.playwright-mcp', '.claude', 'node_modules', '.venv', '.pytest_cache'}
for root, dirs, files in os.walk('.'):
 dirs[:] = [d for d in dirs if d not in skip]
 for f in files:
 if f.endswith('.py'):
 path = os.path.join(root, f)
 try:
 with open(path) as fh:
 ast.parse(fh.read())
 except SyntaxError as e:
 errors.append(path + ': ' + str(e))
 print('FAIL: ' + path)
if errors:
 print(str(len(errors)) + ' syntax errors found')
 sys.exit(1)
else:
 print('All Python files pass syntax check')
