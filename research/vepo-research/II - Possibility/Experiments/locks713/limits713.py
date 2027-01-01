from tiny713 import tiny,dual
tiny()
dual(10,False)
try:dual(10,True)
except OverflowError as exc:print('unknown',str(exc))
dual(60,False)
