import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from proof import sheet
p = f"fonts/ttf/Kovra-{sys.argv[1]}.ttf"
lines = [(p, 260, t) for t in sys.argv[3:]]
print(sheet([p], lines, sys.argv[2], width=2400))
