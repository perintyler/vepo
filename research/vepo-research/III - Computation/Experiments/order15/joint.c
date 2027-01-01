#include <stdio.h>
#include <assert.h>
#include <stdlib.h>
#include <string.h>
typedef __uint128_t Set;
enum { A=321,N=107,M=5000 };
int nr,na; char acts[A][9],rows[N][5],pairs[10]; Set dest[4000][N];
int cmp(const void*x,const void*y){return *(const char*)x-*(const char*)y;}
void generate(void){
    int k=0;
    for(int i=0;i<5;i++)for(int j=i+1;j<5;j++)pairs[k++]=(1<<i)|(1<<j);
    for(int r=0;r<10000;r++){
        char v[5]={0};int z=r,seen=0;
        for(int i=0;i<4;i++,z/=10)for(int j=0;j<5;j++)if(pairs[z%10]>>j&1)v[j]|=1<<i;
        qsort(v,5,1,cmp);
        for(int i=0;i<nr;i++)if(!memcmp(rows[i],v,5))seen=1;
        if(!seen){assert(nr<N);memcpy(rows[nr++],v,5);}
    }
}
void paths(int x,int y,char*s,int n){
    if(x==4&&y==4){s[n]=0;assert(na<A);strcpy(acts[na++],s);return;}
    if(x<4){s[n]='L';paths(x+1,y,s,n+1);}
    if(y<4){s[n]='R';paths(x,y+1,s,n+1);}
    if(x<4&&y<4){s[n]='S';paths(x+1,y+1,s,n+1);}
}
int safe(const char*s,int x,int y,int mode){
    int i=0,j=0,l=0,r=0,m=0,lo=0,hi=12;
    for(;*s;s++){
        int a=(*s!='R') && ((x>>i++)&1);
        int b=(*s!='L') && ((y>>j++)&1);
        if(*s=='S'){
            if(a!=b)return 0;
            if(!(mode&2))continue;
            m+=a;l++;r++;
        }else{l+=*s=='L';r+=*s=='R';m+=a+b;}
        if(l==r){if(m>r)return 0;continue;}
        int z=12*(m-r)/(l-r);
        if(l>r&&z>lo)lo=z;
        if(l<r&&z<hi)hi=z;
        if(lo>hi)return 0;
    }
    return (mode&1)||lo==0||hi==12;
}
int match(int*opts,unsigned used,int depth){
    if(depth==5)return 1;
    for(unsigned t=opts[depth]&~used;t;t&=t-1)
        if(match(opts,used|(t&-t),depth+1))return 1;
    return 0;
}
typedef struct { unsigned long long p[4]; } Rules;
Rules down[256],rules[4000];
int total, first, n, both, other, choice[70], num, masks[16][16];
int have(Rules s,int k){return (s.p[k/64]>>(k%64))&1;}
void mark(Rules *s,int k){s->p[k/64]|=1ULL<<(k%64);}
int sub(Rules a, Rules b){
    for(int i=0;i<4;i++)if(a.p[i]&~b.p[i])return 0;
    return 1;
}
Rules plus(Rules a,Rules b){
    for(int i=0;i<4;i++)a.p[i]|=b.p[i];
    return a;
}
int dominates(int a,int b){
    int d=0;
    for(;a||b;a>>=1,b>>=1){
        d+=(a&1)-(b&1); if(d<0)return 0;
    }
    return 1;
}
unsigned long calls;
void refine(Rules r,int at){
    assert(++calls<3000000);
    for(int j=first;j<total;j++)if(sub(rules[j],r))return;
    while(at<num){
        int x=choice[at++], y=x^other;
        if(!have(r,x)&&!have(r,y)){
            refine(plus(r,down[x]),at);
            refine(plus(r,down[y]),at);
            return;
        }
    }
    for(int j=first;j<total;j++)if(sub(r,rules[j]))rules[j--]=rules[--total];
    assert(total<4000);
    rules[total++]=r;
}
void build(int a){
    char *s=acts[a]; n=strlen(s);both=other=num=0;first=total;
    for(int k=0;k<n;k++)if(s[k]=='S')both|=1<<k;else other|=1<<k;
    for(int z=0;z<(1<<n);z++)if((z&both)==both&&__builtin_popcount(z)==4&&z<(z^other))choice[num++]=z;
    Rules r={{0}};
    for(int x=0;x<16;x++)for(int y=0;y<16;y++){
        int i=0,j=0,z=0,ok=1;
        for(int k=0;k<n;k++){
            int l=s[k]!='R'&&((x>>i++)&1), b=s[k]!='L'&&((y>>j++)&1);
            if(s[k]=='S'&&l!=b)ok=0;
            z|=(l|b)<<k;
        }
        masks[x][y]=ok?z:-1;
        if(safe(s,x,y,3)){assert(ok);mark(&r,z);}
    }
    refine(r,0);
}
int origin[4000];
void prepare(int mode){
    assert(mode==4);
    for(int z=0;z<256;z++)for(int y=0;y<256;y++)if(dominates(z,y))mark(&down[z],y);
    for(int a=0;a<A;a++){
        build(a);
        for(int t=first;t<total;t++){
            origin[t]=a;
            int ok[16][16],options[16][N];
            for(int x=0;x<16;x++){
                for(int y=0;y<16;y++)ok[x][y]=masks[x][y]>=0&&have(rules[t],masks[x][y]);
                for(int v=0;v<N;v++){
                    int o=0;for(int j=0;j<5;j++)o|=ok[x][(int)rows[v][j]]<<j;
                    options[x][v]=o;
                }
            }
            for(int u=0;u<N;u++)for(int v=0;v<N;v++){
                int opts[5];for(int i=0;i<5;i++)opts[i]=options[(int)rows[u][i]][v];
                if(match(opts,0,0))dest[t][u]|=(Set)1<<v;
            }
        }
    }
    printf("mode=%d actions=%d configurations=%d refinements=%lu choices=%d pairs=%d\n",mode,na,nr,calls,total,total*N*N);
}
Set states[M];int alive[M],parent[M],via[M],count;
void dump(Set z){printf("%016llx%016llx",(unsigned long long)(z>>64),(unsigned long long)z);}
void path(int i){
    if(i){path(parent[i]);printf(" %s:%d ",acts[origin[via[i]]],via[i]);}
    dump(states[i]);
}
int lowbit(Set z){return (unsigned long long)z?__builtin_ctzll(z):64+__builtin_ctzll(z>>64);}
void run(void){
    int visits=0,edges=0;
    states[0]=((Set)1<<N)-1;count=alive[0]=1;
    for(int i=0;i<count;i++)if(alive[i]){
        visits++;
        for(int a=0;a<total;a++){
            assert(++edges<=1500000);
            Set next=0;
            for(Set t=states[i];t;t&=t-1)next|=dest[a][lowbit(t)];
            if(!next){printf("empty ");path(i);printf(" %s:%d\n",acts[origin[a]],a);goto done;}
            int seen=0;
            for(int j=0;j<count;j++)if(alive[j]&&(next&states[j])==states[j]){seen=1;break;}
            if(seen)continue;
            if(count==M){printf("limit\n");goto done;}
            for(int j=0;j<count;j++)if(alive[j]&&(next&states[j])==next)alive[j]=0;
            states[count]=next;alive[count]=1;parent[count]=i;via[count++]=a;
        }
    }
    printf("closed\n");
    for(int i=0;i<count;i++)if(alive[i]){dump(states[i]);puts("");}
done:
    printf("stored=%d expanded=%d actions=%d\n",count,visits,edges);
}
int main(int argc,char **argv){
    assert(argc==2);generate();char s[9];paths(0,0,s,0);assert(nr==N&&na==A);
    prepare(atoi(argv[1]));run();
}

