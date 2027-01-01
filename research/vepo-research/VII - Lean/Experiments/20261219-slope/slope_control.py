"""Finite regression for the arithmetic lemmas and the first difficult detour."""
from certificate import cap as u

if not __debug__:
    raise SystemExit("run with assertions")
small = []
checks = 0
for t in range(1,241):
    for k in range(2,t+2):
        checks += 1
        c = 1<<t
        b = u(t,k)
        a = u(t,k+1)
        if k*(b+1)<=c:
            assert (k+1)*a<=(k-1)*b
        if (k+1)*a+b>c:
            assert b==c//k
            if b+k*k > u(t-1,k)+u(t-1,k-1):
                assert t<=12
                if b*k<c:
                    small.append((t,k))
assert small==[(4,3),(5,3),(6,3),(8,5),(9,5),(9,6),(10,6),(11,6),(11,7),(12,7)]
print(checks,"cells, positive remainders with insufficient reserve",small)

# This enlarged maximum is stronger than required by the uniform parent.
assert 7*u(10,7)==(1<<9)+6*u(9,6)
g,h = 85,2
for t in (9,8,7):
    y=max(h,g-u(t-1,5))
    print("same-side rule",t,g,h,"leaves",y,h,"on success")
    g=y
assert g==2 and u(6,7)==1
# Instead send one seven to success and peel the rest. The right state
# is one six and seven fives. Keep the six and peel all five-groups.
assert u(6,7)>=1 and 7+8<=64
assert u(5,6)>=1 and 6+7<=32 and u(5,4)>=7
print("detour fits. U frontier", u(163,128), 2**121, u(164,128))
assert u(163,128)<2**121<=u(164,128)
