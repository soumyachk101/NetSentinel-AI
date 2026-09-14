import subprocess
import sys

filepath = '/Users/soumyachakraborty/Documents/04-Hackathons/SIH 153/create_video.py'
with open(filepath, 'r') as f:
 lines = f.readlines()

def count_leading_spaces(line):
 stripped = line.lstrip()
 if not stripped:
 return 0
 return len(line) - len(stripped)

fixed = []
for line in lines:
 stripped = line.rstrip('\n')
 if not stripped:
 fixed.append('\n')
 continue

 leading = count_leading_spaces(stripped)
 if leading == 0:
 fixed.append(stripped + '\n')
 elif leading == 1:
 fixed.append(' ' + stripped.lstrip() + '\n')
 else:
 fixed.append(stripped + '\n')

with open(filepath, 'w') as f:
 f.writelines(fixed)
print('Indentation fixed - all single-space replaced with 4-space.')
result = subprocess.run([sys.executable, '-m', 'py_compile', filepath], capture_output=True, text=True)
if result.returncode != 0:
 print('Syntax error:', result.stderr)
else:
 print('Syntax OK')
