import itertools, heapq, time, os
import pandas as pd

def load():
    df=pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)),'dataset_genshin.csv'),keep_default_na=False)
    df=df.sort_values('ikt',ascending=False,kind='stable').reset_index(drop=True)
    return df

class Prob:
    """Persoalan: pilih k karakter dari pool, maksimalkan skor tim; maks M karakter bintang 5.

    Syarat opsional (semua kosong secara bawaan, sehingga perilaku asli tidak berubah):
      fixed : indeks karakter terkunci (solusi parsial awal S0); pencarian dilakukan atas kandidat sisa
              dengan k' = k - |S0|, tetapi skor, batas M, syarat elemen, dan R(T) dihitung atas tim penuh S0 + T.
      req   : ((elemen, N), ...) tim penuh memuat >= N karakter berelemen itu (elemen harus berbeda).
      rmin  : bonus elemen minimal, R(T) >= rmin.
    """
    def __init__(s,ikt,elem,star5,k=4,M=2,beta=0.10,fixed=(),req=(),rmin=0):
        s.v=list(ikt); s.e=list(elem); s.s5=list(star5); s.n=len(s.v); s.k=k; s.M=M; s.beta=beta
        s.fixed=tuple(sorted(fixed)); s.req=tuple((e,N) for e,N in req if N>0); s.rmin=rmin
        fs=set(s.fixed)
        s.cand=[i for i in range(s.n) if i not in fs]     # kandidat sisa, urutan IKT menurun
        s.m=len(s.cand); s.k2=k-len(s.fixed)
        s.extra=bool(s.req) or s.rmin>0                      # ada syarat selain batas M
    def score(s,idx):
        base=sum(s.v[i] for i in idx)
        cnt={}
        for i in idx:
            e=s.e[i]
            if e!='None': cnt[e]=cnt.get(e,0)+1
        res=sum(1 for c in cnt.values() if c>=2)
        return base+s.beta*res
    def feasible_extra(s,idx):
        """Syarat elemen dan bonus elemen minimal pada tim penuh idx (batas M diperiksa terpisah)."""
        cnt={}
        for i in idx:
            e=s.e[i]
            if e!='None': cnt[e]=cnt.get(e,0)+1
        for e,N in s.req:
            if cnt.get(e,0)<N: return False
        return sum(1 for c in cnt.values() if c>=2)>=s.rmin
    def feasible(s,idx):
        return sum(s.s5[i] for i in idx)<=s.M and (not s.extra or s.feasible_extra(idx))
    # --- bantu untuk pemangkasan syarat elemen (hitungan sufiks atas kandidat) ---
    def suffix_counts(s):
        suf=[]
        for e,_ in s.req:
            a=[0]*(s.m+1)
            for j in range(s.m-1,-1,-1): a[j]=a[j+1]+(1 if s.e[s.cand[j]]==e else 0)
            suf.append(a)
        return suf
    def req_dead(s,have,rem,start,suf):
        """True bila syarat elemen mustahil dipenuhi: kekurangan > sisa slot, atau sisa kandidat elemen itu tak cukup."""
        need=0
        for t,(e,N) in enumerate(s.req):
            d=N-have[t]
            if d>0:
                if d>suf[t][start]: return True
                need+=d
        return need>rem
    def completable(s,T):
        """Tim parsial T (penuh, termasuk S0) masih bisa dilengkapi memenuhi batas M dan syarat elemen?"""
        slots=s.k-len(T); n5=sum(s.s5[i] for i in T)
        if n5>s.M: return False
        inT=set(T); need_tot=0; stars=0; non_used=0
        pool=[i for i in s.cand if i not in inT]
        tot_non=sum(1 for i in pool if not s.s5[i]); tot_star=len(pool)-tot_non
        for e,N in s.req:
            d=N-sum(1 for i in T if s.e[i]==e)
            if d<=0: continue
            a=sum(1 for i in pool if s.e[i]==e and not s.s5[i]); b=sum(1 for i in pool if s.e[i]==e and s.s5[i])
            if d>a+b: return False
            tn=min(d,a); need_tot+=d; non_used+=tn; stars+=d-tn
        if need_tot>slots: return False
        allow=s.M-n5-stars
        if allow<0: return False
        fill=slots-need_tot
        f_non=min(fill,tot_non-non_used)
        return fill-f_non<=min(allow,tot_star-stars)

def _team(p,S): return tuple(sorted(p.fixed+tuple(S)))

# 1. Brute force: bangkitkan semua kombinasi k' dari kandidat, periksa kelayakan tim penuh, hitung skor
def brute_force(p):
    best=-1;bt=None;cnt=0;feas=0
    for c in itertools.combinations(p.cand,p.k2):
        cnt+=1
        full=p.fixed+c if p.fixed else c
        if not p.feasible(full): continue
        feas+=1
        sc=p.score(full)
        if sc>best: best=sc;bt=full
    if bt is None: return None,None,{'nodes':cnt,'feasible':feas}
    return best,tuple(sorted(bt)),{'nodes':cnt,'feasible':feas}

# 2. Greedy: himpunan kandidat C, seleksi = skor marginal terbesar, kelayakan = batas jumlah karakter bintang 5 per tim.
#    Dengan syarat opsional: kelayakan juga memeriksa "masih bisa dilengkapi" (syarat elemen) dan, pada slot terakhir,
#    kelayakan penuh (termasuk bonus elemen minimal). Greedy tidak menjamin menemukan tim layak untuk bonus elemen minimal.
def greedy(p,use_resonance=True):
    S=list(p.fixed);C=set(p.cand)
    while len(S)<p.k:
        bestx=None;bg=-1;last=len(S)+1==p.k
        for x in p.cand:
            if x not in C: continue
            if sum(p.s5[i] for i in S)+p.s5[x]>p.M: continue
            if p.extra:
                T=S+[x]
                if last:
                    if not p.feasible_extra(T): continue
                elif p.req and not p.completable(T): continue
            g=(p.score(S+[x])-p.score(S)) if use_resonance else p.v[x]
            if g>bg: bg=g;bestx=x
        if bestx is None: return None,None,{'nodes':0}
        S.append(bestx);C.discard(bestx)
    return p.score(S),tuple(sorted(S)),{'nodes':0}

# 3. Runut-balik: DFS pada pohon ruang status, fungsi pembatas = batas jumlah karakter bintang 5 per tim.
#    Pemangkasan aman tambahan (hanya aktif bila ada syarat elemen): simpul mati bila kekurangan wajib elemen > sisa slot
#    atau sisa kandidat elemen itu (hitungan sufiks) tidak cukup. Pemeriksaan akhir di daun tetap dilakukan.
def backtracking(p):
    best=[-1,None];nodes=[0];S=[];cand=p.cand;m=p.m;k2=p.k2
    suf=p.suffix_counts() if p.req else None
    rt={e:t for t,(e,_) in enumerate(p.req)}
    have=[sum(1 for i in p.fixed if p.e[i]==e) for e,_ in p.req]
    def rec(start,n5):
        nodes[0]+=1
        if p.req and p.req_dead(have,k2-len(S),start,suf): return
        if len(S)==k2:
            full=p.fixed+tuple(S)
            if p.extra and not p.feasible_extra(full): return
            sc=p.score(full)
            if sc>best[0]: best[0]=sc;best[1]=full
            return
        for j in range(start,m-(k2-len(S))+1):
            i=cand[j]
            if n5+p.s5[i]>p.M: continue   # simpul mati
            t=rt.get(p.e[i])
            if t is not None: have[t]+=1
            S.append(i);rec(j+1,n5+p.s5[i]);S.pop()
            if t is not None: have[t]-=1
    rec(0,sum(p.s5[i] for i in p.fixed))
    if best[1] is None: return None,None,{'nodes':nodes[0]}
    return best[0],tuple(sorted(best[1])),{'nodes':nodes[0]}

# 4. Branch & Bound (Algoritma Global B&B pada materi): antrian prioritas berdasarkan cost c^ terkecil.
#    Kasus maksimasi diubah menjadi minimasi: c^(i) = -(taksiran skor tertinggi yang dapat dicapai lewat simpul i).
#    Simpul solusi diberi cost eksak; simpul solusi pertama yang terambil dari antrian adalah solusi optimal.
#    Dengan syarat opsional: jumlah IKT awal = jumlah IKT S0, batas bonus elemen tetap floor(k/2) (admissible),
#    daun yang tidak layak dibuang, dan simpul yang mustahil memenuhi syarat elemen dibuang.
def branch_and_bound(p):
    cand=p.cand;m=p.m;k2=p.k2
    pref=[0]
    for i in cand: pref.append(pref[-1]+p.v[i])      # kandidat sudah urut menurun menurut ikt
    maxres=p.k//2
    def ub(nxt,ssum,r):
        j=min(nxt+r,m)
        return ssum+(pref[j]-pref[nxt])+p.beta*maxres
    s0=0
    for i in p.fixed: s0+=p.v[i]
    n50=sum(p.s5[i] for i in p.fixed)
    if k2==0:
        ok=p.feasible(p.fixed)
        return (p.score(p.fixed),tuple(p.fixed),{'nodes':0,'generated':1}) if ok else (None,None,{'nodes':0,'generated':1})
    suf=p.suffix_counts() if p.req else None
    have0=[sum(1 for i in p.fixed if p.e[i]==e) for e,_ in p.req]
    expanded=0;generated=1;tie=0
    heap=[(-ub(0,s0,k2),0,0,s0,n50,())]
    while heap:
        c,_,nxt,ssum,n5,S=heapq.heappop(heap)
        if len(S)==k2: return -c,_team(p,S),{'nodes':expanded,'generated':generated}   # simpul solusi
        expanded+=1
        r=k2-len(S)
        for j in range(nxt,m-r+1):
            i=cand[j]
            if n5+p.s5[i]>p.M: continue       # simpul mati (melanggar batasan)
            ns=S+(i,);nss=ssum+p.v[i]
            if len(ns)==k2:
                full=p.fixed+ns
                if p.extra and not p.feasible_extra(full): continue   # daun tidak layak dibuang
                u=p.score(full)
            else:
                if p.req:
                    have=[h+sum(1 for x in ns if p.e[x]==e) for h,(e,_) in zip(have0,p.req)]
                    if p.req_dead(have,k2-len(ns),j+1,suf): continue
                u=ub(j+1,nss,k2-len(ns))
            tie+=1;generated+=1
            heapq.heappush(heap,(-u,tie,j+1,nss,n5+p.s5[i],ns))
    return None,None,{'nodes':expanded,'generated':generated}

def timed(f,*a,**k):
    t=time.perf_counter();r=f(*a,**k);return r+(time.perf_counter()-t,)

# ---------- pembentukan kumpulan (pool) dan persoalan, mengikuti demo web ----------
def mulberry32(a):
    """Port persis mulberry32 pada demo web, agar subset acak berseed sama identik."""
    a&=0xFFFFFFFF; M=0xFFFFFFFF
    def nxt():
        nonlocal a
        a=(a+0x6D2B79F5)&M
        t=((a^(a>>15))*(1|a))&M
        t=(((t+(((t^(t>>7))*(61|t))&M))&M)^t)
        return ((t^(t>>14))&M)/4294967296
    return nxt

def pool_indices(N,n,seed=1,lock=(),ban=(),ban_elem=(),elems=None):
    """Indeks pool efektif (terurut): subset acak n dari N, ditambah karakter terkunci, dikurangi karakter/elemen terlarang.
    elems: daftar elemen tiap karakter (untuk ban_elem)."""
    if n>=N: idx=list(range(N))
    else:
        r=mulberry32(int(seed) or 0); idx=list(range(N))
        for i in range(N-1,0,-1):
            j=int(r()*(i+1)); idx[i],idx[j]=idx[j],idx[i]
        idx=idx[:n]
    s=set(idx)|set(lock)
    ban=set(ban); be=set(ban_elem)
    return sorted(i for i in s if i not in ban and not (elems is not None and elems[i] in be))

def make_problem(df,n=None,seed=1,k=4,M=2,beta=0.10,lock=(),ban=(),ban_elem=(),req=(),rmin=0):
    """df: hasil load(); lock/ban: indeks baris df; req: ((elemen,N),...). Mengembalikan (Prob, daftar indeks df pool)."""
    N=len(df); n=N if n is None else n
    pool=pool_indices(N,n,seed,lock,ban,ban_elem,df.element.tolist())
    pos={d:i for i,d in enumerate(pool)}
    ikt=[df.ikt.iloc[d] for d in pool]; el=[df.element.iloc[d] for d in pool]; s5=[int(df.rarity.iloc[d]==5) for d in pool]
    p=Prob(ikt,el,s5,k,M,beta,fixed=[pos[d] for d in lock],req=req,rmin=rmin)
    return p,pool
