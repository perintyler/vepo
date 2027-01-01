"""All projected one-word impacts and relaxed alternatives."""
from historybranchraw_native_control import project
from historybranchsymbols_selected_control import joint,words
from historybranchsymbols_tips_control import obligations


def run(where,build=False):
    order,gs=project()
    count=0
    for w in words(3,4):
        row=[joint(h,[order[x] for x in w]) for h in gs]
        for s,r in enumerate(row):
            mask=sum(1<<j for j in range(3) if row[s^(1<<j)]!=r)
            assert obligations(s,mask)<=w.count(6)
            count+=1
    # At the all-present target, omit the single flip of the third coordinate.
    w=[order[x] for x in [2,3,6]]
    row=[joint(h,w) for h in gs]
    assert row[0]==row[4] and row[0] not in (row[1],row[2]) and len(w)<4
    print(count,"projected payments and a one-neighbor omission")
