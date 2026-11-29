import sys

from tally import read, total

for client, mins in sorted(total(read(sys.argv[1])).items()):
    print(f"{client}\t{mins // 60}:{mins % 60:02d}")
