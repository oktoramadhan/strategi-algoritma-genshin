import json, os, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams['font.family']='DejaVu Serif'
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
R=json.load(open('results.json'))
e1,e2,e3,e4=R['e1'],R['e2'],R['e3'],R['e4']
sty={'BF':('o','-','#111','Brute Force'),'BT':('s','--','#555','Runut-balik'),'BB':('^','-','#999','Branch & Bound'),'G':('x',':','#000','Greedy')}
# fig1 waktu vs n
fig,ax=plt.subplots(figsize=(3.4,2.5))
ns=[r['n'] for r in e3]+[123]
for k in ['BF','BT','BB','G']:
    nm={'BF':'Brute Force','BT':'Runut-balik','BB':'Branch & Bound','G':'Greedy'}[k]
    full={'BF':e1['Brute Force']['time'],'BT':e1['Runut-balik']['time'],'BB':e1['Branch & Bound']['time'],'G':e1['Greedy (marginal)']['time']}[k]
    y=[r[k] for r in e3]+[full]; m,ls,c,l=sty[k]
    ax.plot(ns,y,marker=m,ls=ls,color=c,lw=1,ms=3.5,label=l)
ax.set_yscale('log'); ax.set_xlabel('Jumlah karakter dalam pool (n)',fontsize=7); ax.set_ylabel('Waktu rata-rata (detik)',fontsize=7)
ax.tick_params(labelsize=6); ax.legend(fontsize=6,frameon=False,loc='upper left')
for s in ['top','right']: ax.spines[s].set_visible(False)
plt.tight_layout(); plt.savefig('fig_t1.png',dpi=300)
# fig2 gap greedy vs beta
fig,ax=plt.subplots(figsize=(3.4,2.3))
for M,(m,ls) in zip([1,2,3,4],[('o','-'),('s','--'),('^','-.'),('d',':')]):
    xs=[r['beta'] for r in e2 if r['M']==M]; ys=[(r['opt']-r['g'])/r['opt']*100 for r in e2 if r['M']==M]
    ax.plot(xs,ys,marker=m,ls=ls,color='#222',lw=1,ms=3.5,label=f'M = {M}')
ax.set_xlabel('Bonus resonansi β',fontsize=7); ax.set_ylabel('Selisih greedy dari optimal (%)',fontsize=7)
ax.set_xticks([0,.05,.1,.2]); ax.tick_params(labelsize=6); ax.legend(fontsize=6,frameon=False)
for s in ['top','right']: ax.spines[s].set_visible(False)
plt.tight_layout(); plt.savefig('fig_t2.png',dpi=300)
# fig3 simpul vs k
fig,ax=plt.subplots(figsize=(3.4,2.3))
ks=[r['k'] for r in e4]
for k,key in [('BF','n_BF'),('BT','n_BT'),('BB','n_BB')]:
    m,ls,c,l=sty[k]; ax.plot(ks,[r[key] for r in e4],marker=m,ls=ls,color=c,lw=1,ms=3.5,label=l)
ax.set_yscale('log'); ax.set_xticks(ks); ax.set_xlabel('Ukuran tim (k)',fontsize=7); ax.set_ylabel('Jumlah simpul/kombinasi',fontsize=7)
ax.tick_params(labelsize=6); ax.legend(fontsize=6,frameon=False,loc='upper left')
for s in ['top','right']: ax.spines[s].set_visible(False)
plt.tight_layout(); plt.savefig('fig_t3.png',dpi=300)
print([ (r['beta'],r['M'],round((r['opt']-r['g'])/r['opt']*100,2),round((r['opt']-r['g0'])/r['opt']*100,2),r['bb_nodes']) for r in e2])
print(e1)
