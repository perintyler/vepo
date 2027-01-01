"""Select one question per distinct reply class."""
from historyviewbasis_question_control import test,classes,cell,execute,product


def run(where,build=False):
    keys=list(product(range(2),repeat=4))
    chosen={cell(k,s):k for k in keys for s in range(4)}
    assert len(chosen)==15
    assert test(keys,list(chosen.values()))
    assert classes(list(chosen.values()))==set(chosen)
    assert execute(where,"#eval (selections (cube 2)).length")==["16"]
    print("15 nonempty classes, 16 subset bound")
