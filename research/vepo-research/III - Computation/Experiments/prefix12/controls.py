from simulate import trial
alpha=set(range(1,128))
first=[bytes([i+33])+bytes([97 if i<2 else 98])+b'a'*512 for i in range(64)]
late=[b'0'+b'a'*512+b'0',b'1'+b'a'*512+b'1',b'1'+b'a'*512+b'2']
for name,words in [('immediate',first),('late_known',late)]:
    masks=[{x} for x in words[0]]
    masks[0]=set(x[0] for x in words)
    r=trial(words,masks,alpha)
    print(name,dict(r))
    if name=='late_known':
        assert r['unary']==512
        assert all(x[-1] not in masks[-1] for x in words[1:])
        assert words[1][-1]!=words[2][-1]
        print('known last branch control, literal-first reads 0')
    else:assert r['unary']==575
