"""Project a mixed-width family and sum the residual price."""
from historyadd_union_control import families,covers,maxima,pool
from historyrefine_policy_control import main
from historykcost_profile_control import realize
from historyinterface_cap_control import project


def run(where,build=False):
    positive=zero=0
    for k in range(5):
        images={p:project([realize(p)],k) for p in pool}
        for target in families():
            projected=set().union(*(images[p] for p in target))
            top=main(projected,k)
            narrow={q for q in target if len(q)<k}
            extra={q for q in narrow if not any(covers(p,q) for p in top)}
            basis=maxima(projected)
            assert basis==top|maxima(extra)
            assert len(basis)==len(top)+len(maxima(extra))
            assert (len(basis)==len(top))==(not extra)
            positive+=bool(extra)
            zero+=not extra
    print("residual adds cost",positive,"no extra",zero)
