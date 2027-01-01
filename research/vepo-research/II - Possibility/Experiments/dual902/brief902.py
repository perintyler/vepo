from dual902 import *
for z in map(json.loads,(E/'main.log').read_text().splitlines()):
    print(z['key'],z['dual']['memo'],z['dual']['proof'],z['old']['work'],z['old']['answer'][:2])
