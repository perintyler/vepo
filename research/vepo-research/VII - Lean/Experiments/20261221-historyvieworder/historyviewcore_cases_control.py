"""Distinguish success, empty witness and two orders of the same failure."""
from historyviewcore_sequence_control import execute,literal_eval


def run(where,build=False):
    code="""#eval [sizeOfCore [[a1],extra 0,extra 1],sizeOfCore [extra 0,extra 1,[a1]],
  sizeOfCore [extra 0,extra 0],(ViewCore.diagnose [[a1]] [extra 0] id [a1]
    SingletonTrace.enough).map List.length].map (fun v => v.getD 99)
"""
    assert literal_eval(execute(where,code)[0])==[2,1,99,0]
    print("order 2 then 1, success and empty rejection")
