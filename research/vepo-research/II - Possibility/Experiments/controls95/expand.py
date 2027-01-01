from ctrl import *
if __name__=='__main__':
    for index,controls in enumerate([[15,23,77,95,51,73,65,75,76,78,80,87],[15,23,77,95,51,73,65,75,76,78,81,116]]):
        H,req=trial(controls,defaults)
        Path(sys.argv[1],f'e{index}.json').write_text(json.dumps([H,sorted(req)]))
