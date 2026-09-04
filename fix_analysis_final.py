import os
import re

def fix_file(fp):
	with open(fp, "r") as f:
		lines = f.readlines()

	new = []
	for line in lines:
		s = line.lstrip(" ")
		if not s:
			new.append(line)
			continue
		n = len(line) - len(s)
		new.append(" " * (n * 4) + s)

	block_starts = ["def ", "class ", "if ", "for ", "while ", "try:", "with "]
	for _ in range(30):
		modified = False
		i = 0
		while i < len(new):
			line = new[i]
			s = line.lstrip(" ")
			if not s:
				i += 1
				continue
			indent = len(line) - len(s)
			if any(s.startswith(k) for k in block_starts):
				j = i + 1
				while j < len(new):
					nl = new[j]
					ns = nl.lstrip(" ")
					if not ns:
						j += 1
						continue
					ni = len(nl) - len(ns)
					if ni == indent:
						new[j] = " " + nl
						modified = True
					if ni <= indent:
						break
					j += 1
			i += 1
		if not modified:
			break

	with open(fp, "w") as f:
		f.writelines(new)
	return True

fix_file("api/routes/analysis.py")
print("Fixed analysis.py")
