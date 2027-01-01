#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using U=uint64_t;

struct Score {int k,l,h,d,minval,maxval;};
struct Bool {int k,l,h;};
struct Entry {U key,value;};
constexpr int MAX=2000000;
static Bool b[MAX];
static U mass[MAX];
static int intern[1<<22];
static Entry memo[1<<20], joint[1<<22];
static vector<Score> s;
static int n,epoch=0,used=2,calls=0,joins=0,misses=0;
static U force;
static bool high;

void need(bool ok,const char *message){
    if(!ok){ cerr<<"stop "<<message<<" nodes "<<used<<" compare "<<calls<<" join "<<joins<<"\n"; exit(2); }
}
U bucket(U x,int width){
    x^=x>>21;
    x*=11400714819323198485ULL;
    return x>>(64-width);
}
int node(int k,int l,int h){
    if(l==h) return l;
    U slot=bucket((U(k)<<42)|(U(l)<<21)|h,22);
    while(int id=intern[slot]){
        if(b[id].k==k && b[id].l==l && b[id].h==h) return id;
        slot=(slot+1)&((1<<22)-1);
    }
    need(used<MAX,"nodes");
    int id=used++;
    intern[slot]=id;
    b[id]={k,l,h};
    assert(((mass[l]+mass[h])&1)==0);
    mass[id]=(mass[l]+mass[h])/2;
    return id;
}
int test(int a,int z,int d,int start){
    need(++calls<=60000000,"comparisons");
    const auto &x=s[a],&y=s[z];
    int k=min(x.k,y.k);
    U remaining=force>>start<<start;
    if(high && remaining) k=min(k,__builtin_ctzll(remaining));
    remaining=remaining>>k<<k;
    if(a==z && !remaining) return d>=0;
    if(d+x.minval>=y.maxval) return 1;
    if(d+x.maxval+(high?2*__builtin_popcountll(remaining):0)<y.minval) return 0;
    assert(k<n && d>=-512 && d<512);
    U key=(U(epoch)<<50)|(U(k)<<44)|(U(d+512)<<34)|(U(a)<<17)|z;
    auto &entry=memo[bucket(key,20)];
    if(entry.key==key) return entry.value;
    int l=x.k==k?x.l:a,h=x.k==k?x.h:a,dx=x.k==k?x.d:0;
    int p=y.k==k?y.l:z,q=y.k==k?y.h:z,dy=y.k==k?y.d:0;
    int dl=d,dh=d+dx-dy;
    if(force>>k&1){
        if(high){p=q; dl=d-dy+2;}
        else {q=p; dh=d+dx;}
    }
    int lowid=test(l,p,dl,k+1);
    int highid=test(h,q,dh,k+1);
    int id=node(k,lowid,highid);
    entry={key,U(id)};
    return id;
}
U both(int a,int z){
    need(++joins<=40000000,"joins");
    if(a>z) swap(a,z);
    if(a==0) return 0;
    if(a==1 || a==z) return mass[z];
    U key=U(a)<<21|z;
    auto &entry=joint[bucket(key,22)];
    if(entry.key==key) return entry.value;
    ++misses;
    auto x=b[a],y=b[z];
    U lo=both(x.k<=y.k?x.l:a,y.k<=x.k?y.l:z);
    U hi=both(x.k<=y.k?x.h:a,y.k<=x.k?y.h:z);
    assert(!((lo+hi)&1));
    entry={key,(lo+hi)/2};
    return entry.value;
}
U witness(int a,int z){
    U p=0;
    while(a>=2 || z>=2){
        auto x=b[a], y=b[z];
        int k=min(x.k,y.k);
        int l=k==x.k?x.l:a, r=k==y.k?y.l:z;
        if(both(l,r)){ a=l; z=r; }
        else{
            p|=U(1)<<k;
            if(k==x.k) a=x.h;
            if(k==y.k) z=y.h;
        }
    }
    assert(a==1 && z==1);
    return p;
}
int main(){
    int size;
    cin>>n>>size;
    assert(cin && n>=1 && n<=60 && size>=2 && size<=120000);
    s.push_back({n,0,0,0,0,0});
    b[0]=b[1]={n,0,0};
    mass[1]=U(1)<<n;
    for(int i=1;i<size;i++){
        int k,l,h,d;
        cin>>k>>l>>h>>d;
        assert(cin && 0<=k && k<n && 0<=l && l<i && 0<=h && h<i && k<s[l].k && k<s[h].k && d>=0 && d<=2);
        s.push_back({k,l,h,d,min(s[l].minval,s[h].minval+d),max(s[l].maxval,s[h].maxval+d)});
    }
    vector<vector<int>> roots;
    for(int i=0;i<2*n;i++){
        cin>>force;
        assert(cin && (force>>(i/2)&1) && !(force>>n));
        high=i%2;
        ++epoch;
        vector<int> row={1};
        int last=__builtin_popcountll(force);
        for(int t=1;t<=last;t++){
            int r=test(size-1,size-1,-t,0);
            assert(r!=0 && mass[r]<=mass[row.back()]);
            row.push_back(r);
        }
        roots.push_back(row);
        cout<<"M "<<i;
        for(int id:row) cout<<" "<<mass[id];
        cout<<"\n";
    }
    cerr<<"nodes "<<used<<" calls "<<calls<<"\n";
    int i,j; while(cin>>i>>j){ assert(0<=i && i<n && 0<=j && j<n && i!=j);
        const auto &a=roots[2*i],&z=roots[2*j+1];
        int top=min(a.size(),z.size())-1;
        cout<<"P "<<i<<" "<<j;
        U last=mass[1];
        int maximum=0;
        for(int t=1;t<=top;t++){
            U cnt=both(a[t],z[t]);
            assert(cnt<=last);
            if(cnt) maximum=t;
            cout<<" "<<cnt;
            last=cnt;
        }
        cout<<" "<<witness(a[maximum],z[maximum])<<"\n";
    }
    cerr<<"joins "<<joins<<" misses "<<misses<<"\n";
}
