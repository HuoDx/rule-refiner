import json
import sys

with open(sys.argv[1], 'r', encoding='utf-8') as fr:
    obj = json.load(fr)
    for line in obj:
        print(line)
    