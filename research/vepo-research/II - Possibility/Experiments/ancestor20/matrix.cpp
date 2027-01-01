#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>

using namespace std;
using U=uint64_t;
struct Entry { U key, both; };
struct Node { int level, low, high; U count; };
static Entry memo[1<<22];
static vector<Node> nodes;
static int visits=0,miss=0;
U intersect(int x,int y) {
    if (++visits>40000000) { cerr<<"cap\n"; exit(2); }
    if (x>y) swap(x,y);
    if (!x) return 0;
    if (x==1 || x==y) return nodes[y].count;
    U key=(U(x)<<20)|y;
    auto &e=memo[(key*11400714819323198485ULL)>>(64-22)];
    if (e.key==key) return e.both;
    ++miss;
    const auto &a=nodes[x], &b=nodes[y];
    U total=intersect(a.level<=b.level?a.low:x,b.level<=a.level?b.low:y)
           +intersect(a.level<=b.level?a.high:x,b.level<=a.level?b.high:y);
    assert(!(total&1));
    e={key,total/2};
    return total/2;
}
int main(){
    int n,k;
    if(!(cin>>n>>k)) return 1;
    assert(0<=n && n<=60 && 2<=k && k<=500002);
    nodes={{1000,0,0,0},{1000,1,1,U(1)<<n}};
    for(int i=2;i<k;i++){
        int t,x,y;
        cin>>t>>x>>y;
        assert(cin && 0<=x && x<i && 0<=y && y<i && t<nodes[x].level && t<nodes[y].level);
        U z=nodes[x].count+nodes[y].count;
        assert(!(z&1));
        nodes.push_back({t,x,y,z/2});
    }
    int a,b;
    while(cin>>a>>b){
        assert(a>=0 && b>=0 && a<k && b<k);
        cout<<a<<" "<<b<<" "<<intersect(a,b)<<"\n";
    }
    cerr<<"visits "<<visits<<" misses "<<miss<<"\n";
}
