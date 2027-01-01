from assemble import *
import os
os.environ['VEPO_BIN']=str(root/'union')
sys.path.insert(0,str(root/'wave6/final'))
import context_edit as editor
folder='research/portfolio/'
path=folder+'pareto.py'
def run():
    files={folder+p.name:p.read_bytes()for p in (base/'final').iterdir()if p.is_file()}
    original=(base/'review'/read('results')['winners']['B']/'B.py').read_bytes()
    raw=write('reviewed-assembly',{**files,path:original})
    tag=prefix+'reviewed-planner'
    if not head(tag):cli('fork',raw['pin'],tag)
    packet=editor.packet(raw['pin'],{path:['frontier']})
    requests=[[path,x,y]for x,y in edits]
    if head(tag)==raw['pin']:editor.apply(tag,packet,requests)
    product=verify(head(tag),files)
    save('product',dict(raw=raw,packet=packet,requests=requests,**product))
    (root/'portfolio.id').write_text(product['pin']+'\n')
    print(product['pin'])
if __name__=='__main__':run()
