import json, random, os, statistics as st
from algos import *
df=load(); S5=(df.rarity==5).astype(int)
def P(idx,k=4,M=2,beta=0.10):
    return Prob(df.ikt.iloc[idx].tolist(),df.element.iloc[idx].tolist(),S5.iloc[idx].tolist(),k,M,beta)
def pool(n,seed):
    r=random.Random(seed); idx=sorted(r.sample(range(len(df)),n)); return idx   # df sudah urut ikt menurun
out={}
# E1 default full pool
allidx=list(range(len(df))); p=P(allidx)
e1={}
for name,f in [('Brute Force',brute_force),('Greedy (marginal)',greedy),('Runut-balik',backtracking),('Branch & Bound',branch_and_bound)]:
    sc,team,info,t=timed(f,p); e1[name]={'score':sc,'team':[df.name.iloc[i] for i in team],'nodes':info['nodes'],'time':t,'feas':info.get('feasible')}
    print(name,round(sc,4),e1[name]['team'],info,round(t,3),flush=True)
sc,team,info,t=timed(greedy,p,False); e1['Greedy (IKT)']={'score':sc,'team':[df.name.iloc[i] for i in team],'nodes':0,'time':t}
out['e1']=e1
# E2 grid
e2=[]
for beta in [0,0.05,0.10,0.20]:
  for M in [1,2,3,4]:
    p=P(allidx,4,M,beta)
    bb=branch_and_bound(p); bt=backtracking(p)
    assert abs(bb[0]-bt[0])<1e-12, (beta,M)
    g=greedy(p); g0=greedy(p,False)
    e2.append({'beta':beta,'M':M,'opt':bb[0],'g':g[0],'g0':g0[0],'bb_nodes':bb[2]['nodes'],'bt_nodes':bt[2]['nodes'],'team':[df.name.iloc[i] for i in bb[1]]})
    print('grid',beta,M,round(bb[0],4),round(g[0],4),round(g0[0],4),flush=True)
out['e2']=e2
# E3 scaling over n
e3=[]
for n,reps in [(20,10),(30,10),(40,10),(60,8),(80,5),(100,4)]:
    rows={'BF':[],'BT':[],'BB':[],'G':[]}; nodes={'BF':[],'BT':[],'BB':[]}; gap=[];opt=0
    for rep in range(reps):
        idx=pool(n,1000*n+rep); p=P(idx)
        bf=timed(brute_force,p); bt=timed(backtracking,p); bb=timed(branch_and_bound,p); g=timed(greedy,p)
        assert abs(bf[0]-bb[0])<1e-12 and abs(bt[0]-bb[0])<1e-12,(n,rep)
        rows['BF'].append(bf[3]);rows['BT'].append(bt[3]);rows['BB'].append(bb[3]);rows['G'].append(g[3])
        nodes['BF'].append(bf[2]['nodes']);nodes['BT'].append(bt[2]['nodes']);nodes['BB'].append(bb[2]['nodes'])
        gap.append((bb[0]-g[0])/bb[0]*100); opt+= abs(bb[0]-g[0])<1e-12
    e3.append({'n':n,'reps':reps,**{k:st.mean(v) for k,v in rows.items()},**{'n_'+k:st.mean(v) for k,v in nodes.items()},'gap_mean':st.mean(gap),'gap_max':max(gap),'greedy_opt':opt})
    print('n',n,e3[-1],flush=True)
out['e3']=e3
# E4 scaling over k (n=40)
e4=[]
for k,M in [(2,1),(3,2),(4,2),(5,3),(6,3)]:
    idx=pool(40,777); p=P(idx,k,M)
    bf=timed(brute_force,p);bt=timed(backtracking,p);bb=timed(branch_and_bound,p)
    assert abs(bf[0]-bb[0])<1e-12 and abs(bt[0]-bb[0])<1e-12,k
    e4.append({'k':k,'M':M,'BF':bf[3],'BT':bt[3],'BB':bb[3],'n_BF':bf[2]['nodes'],'n_BT':bt[2]['nodes'],'n_BB':bb[2]['nodes']})
    print('k',e4[-1],flush=True)
out['e4']=e4
json.dump(out,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'results.json'),'w'),indent=1)
print('DONE')
