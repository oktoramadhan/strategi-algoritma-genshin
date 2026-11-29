import itertools, heapq, time, os
import pandas as pd

def load():
    df=pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)),'dataset_genshin.csv'),keep_default_na=False)
    df=df.sort_values('ikt',ascending=False,kind='stable').reset_index(drop=True)
    return df

class Prob:
    """Persoalan: pilih k karakter dari pool, maksimalkan skor tim; batas jumlah karakter bintang 5 per tim = M."""
    def __init__(s,ikt,elem,star5,k=4,M=2,beta=0.10):
        s.v=list(ikt); s.e=list(elem); s.s5=list(star5); s.n=len(s.v); s.k=k; s.M=M; s.beta=beta
    def score(s,idx):
        base=sum(s.v[i] for i in idx)
        cnt={}
        for i in idx:
            e=s.e[i]
            if e!='None': cnt[e]=cnt.get(e,0)+1
        res=sum(1 for c in cnt.values() if c>=2)
        return base+s.beta*res
    def feasible(s,idx): return sum(s.s5[i] for i in idx)<=s.M

# 1. Brute force: bangkitkan semua kombinasi k dari n, periksa kelayakan, hitung skor
def brute_force(p):
    best=-1;bt=None;cnt=0;feas=0
    for c in itertools.combinations(range(p.n),p.k):
        cnt+=1
        if not p.feasible(c): continue
        feas+=1
        sc=p.score(c)
        if sc>best: best=sc;bt=c
    return best,bt,{'nodes':cnt,'feasible':feas}

# 2. Greedy: himpunan kandidat C, seleksi = skor marginal terbesar, kelayakan = batas jumlah karakter bintang 5 per tim
def greedy(p,use_resonance=True):
    S=[];C=set(range(p.n))
    while len(S)<p.k:
        bestx=None;bg=-1
        for x in C:
            if sum(p.s5[i] for i in S)+p.s5[x]>p.M: continue
            g=(p.score(S+[x])-p.score(S)) if use_resonance else p.v[x]
            if g>bg: bg=g;bestx=x
        if bestx is None: return None,None,{'nodes':0}
        S.append(bestx);C.discard(bestx)
    return p.score(S),tuple(sorted(S)),{'nodes':0}

# 3. Runut-balik: DFS pada pohon ruang status, fungsi pembatas = kelayakan (batas jumlah karakter bintang 5 per tim)
def backtracking(p):
    best=[-1,None];nodes=[0]
    def rec(start,S,n5):
        nodes[0]+=1
        if len(S)==p.k:
            sc=p.score(S)
            if sc>best[0]: best[0]=sc;best[1]=tuple(S)
            return
        for i in range(start,p.n-(p.k-len(S))+1):
            if n5+p.s5[i]>p.M: continue   # simpul mati
            S.append(i);rec(i+1,S,n5+p.s5[i]);S.pop()
    rec(0,[],0)
    return best[0],best[1],{'nodes':nodes[0]}

# 4. Branch & Bound (Algoritma Global B&B pada materi): antrian prioritas berdasarkan cost c^ terkecil.
#    Kasus maksimasi diubah menjadi minimasi: c^(i) = -(taksiran skor tertinggi yang dapat dicapai lewat simpul i).
#    Simpul solusi diberi cost eksak; simpul solusi pertama yang terambil dari antrian adalah solusi optimal.
def branch_and_bound(p):
    pref=[0]
    for x in p.v: pref.append(pref[-1]+x)      # pool sudah urut menurun menurut ikt
    maxres=p.k//2
    def ub(nxt,ssum,r):
        j=min(nxt+r,p.n)
        return ssum+(pref[j]-pref[nxt])+p.beta*maxres
    expanded=0;generated=1;tie=0
    heap=[(-ub(0,0.0,p.k),0,0,0.0,0,())]
    while heap:
        c,_,nxt,ssum,n5,S=heapq.heappop(heap)
        if len(S)==p.k: return -c,S,{'nodes':expanded,'generated':generated}   # simpul solusi
        expanded+=1
        r=p.k-len(S)
        for i in range(nxt,p.n-r+1):
            if n5+p.s5[i]>p.M: continue       # simpul mati (melanggar batasan)
            ns=S+(i,);nss=ssum+p.v[i]
            u=p.score(ns) if len(ns)==p.k else ub(i+1,nss,p.k-len(ns))
            tie+=1;generated+=1
            heapq.heappush(heap,(-u,tie,i+1,nss,n5+p.s5[i],ns))
    return None,None,{'nodes':expanded,'generated':generated}

def timed(f,*a,**k):
    t=time.perf_counter();r=f(*a,**k);return r+(time.perf_counter()-t,)
