from ctrl import *
H,req=trial([15,23,77,95,11,125,116,99],defaults)
Path(sys.argv[1],'target.json').write_text(json.dumps([H,sorted(req)]))
