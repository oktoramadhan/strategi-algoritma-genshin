"""Membangun dataset_genshin.csv (123 karakter + IKT) dari paket npm genshin-db 5.2.15.

Langkah:
  npm pack genshin-db@5.2.15
  tar xzf genshin-db-5.2.15.tgz
  python build_dataset_ikt.py package/src/min/data.min.json
"""
import json, sys, pandas as pd
src=sys.argv[1] if len(sys.argv)>1 else 'package/src/min/data.min.json'
d=json.load(open(src,encoding='utf8'))
ch=d['data']['English']['characters']; st=d['stats']['characters']; cv=d['curve']['characters']
rows=[]
for key,c in ch.items():
    s=st.get(key)
    if not s: continue
    p=s['promotion'][-1]
    if p['maxlevel']!=90: continue
    L=cv['90']; f=lambda k:(s['base'][k]*L[s['curve'][k]]+p[k])
    rows.append(dict(name=c['name'],rarity=c['rarity'],element=c['elementText'],weapon=c['weaponText'],
        substat=c['substatText'],base_hp=s['base']['hp'],base_atk=s['base']['attack'],base_def=s['base']['defense'],
        hp90=f('hp'),atk90=f('attack'),def90=f('defense')))
df=pd.DataFrame(rows)
df=df[~df.name.isin(['Lumine','Manekin','Manekina'])].reset_index(drop=True)   # duplikat statistik Aether
mm=lambda s:(s-s.min())/(s.max()-s.min())
df['ikt']=0.5*mm(df.atk90)+0.25*mm(df.hp90)+0.25*mm(df.def90)
df.to_csv('dataset_genshin.csv',index=False)
print(len(df),'karakter ->',  'dataset_genshin.csv')
