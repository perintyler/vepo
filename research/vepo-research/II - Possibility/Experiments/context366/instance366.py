from scope356 import cases
import json
key,V,C,rep,R,L,*_=next(row for row in cases()if row[0]=='global'and len(row[1])==2183)
print(json.dumps([V,C,rep,R],sort_keys=True,separators=(',',':')))
