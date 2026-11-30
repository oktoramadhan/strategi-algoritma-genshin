"""Uji kesesuaian demo web dengan algos.py pada syarat komposisi opsional.

Tiap kasus diatur lewat antarmuka demo (kontrol sebenarnya), dijalankan, lalu skor, jumlah simpul (Brute Force,
Runut-balik, Branch & Bound), dan anggota tim dibandingkan dengan hasil Python. Kasus yang ditolak antarmuka harus
juga tidak layak menurut Python. Butuh playwright (lihat requirements.txt) dan chromium: python -m playwright install chromium
Jalankan: python uji_demo_js.py   (sekitar 2 menit)
"""
import os, random
import uji_syarat as U
from playwright.sync_api import sync_playwright

A, df = U.A, U.df
HTML = 'file://' + os.path.join(os.path.dirname(os.path.abspath(__file__)), 'demo_tim_genshin.html')
SET = """(P)=>{
  const $=id=>document.getElementById(id);
  const set=(id,v)=>{$(id).value=v;$(id).dispatchEvent(new Event('input',{bubbles:true}));$(id).dispatchEvent(new Event('change',{bubbles:true}))};
  $('creset').click();
  set('n',P.n);set('seed',P.seed);set('M',P.M);set('b',P.beta);set('rmin',P.rmin);
  P.req.forEach(([e,n],i)=>{set('rq'+(i+1)+'e',e);set('rq'+(i+1)+'n',n)});
  P.lock.forEach((d,i)=>set('lk'+(i+1),String(d)));
  P.ban.forEach(d=>{$('banSel').value=String(d);$('banAdd').click()});
  P.ban_elem.forEach(e=>{const c=$('be_'+e);c.checked=true;c.dispatchEvent(new Event('change',{bubbles:true}))});
  ['aBF','aBT','aBB','aG'].forEach(i=>$(i).checked=true);
  $('conserr').hidden=true;window.__last=null;$('run').click();
}"""

def main():
    rng = random.Random(777); cases = []
    for n in [20, 30, 40]:
        for _ in range(45): cases.append(U.kasus(rng, n))
    for _ in range(2): cases.append(U.kasus(rng, 123))
    salah = []; dibanding = 0; ditolak = 0
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page(); galat = []
        pg.on('pageerror', lambda e: galat.append(str(e)))
        pg.goto(HTML)
        pg.wait_for_function("window.__last!==null && !document.getElementById('run').disabled", timeout=60000)
        for par, p, pool in cases:
            res = U.jalankan(p, pool)
            nodes = {nm: f(p)[2].get('nodes', 0) for nm, f in [('BF', A.brute_force), ('BT', A.backtracking), ('BB', A.branch_and_bound)]} if par['n'] < 123 else None
            pg.evaluate(SET, par)
            pg.wait_for_function("(window.__last!==null && !document.getElementById('run').disabled) || !document.getElementById('conserr').hidden", timeout=120000)
            last = pg.evaluate("window.__last")
            if last is None:
                ditolak += 1
                if res['BF'][0] is not None or res['BB'][0] is not None: salah.append((par, 'ditolak antarmuka tetapi layak di Python'))
                continue
            for key, x in zip(['BF', 'BT', 'BB', 'G'], last):
                ps, pt = res[key]
                jt = tuple(sorted(int(df.index[df.name == t][0]) for t in x['team'])) if x.get('team') else None
                ok = ((ps is None) == (x.get('score') is None)) and (ps is None or abs(ps - x['score']) < 1e-9) and jt == pt
                if ok and nodes and key != 'G': ok = (x.get('nodes') or 0) == nodes[key]
                if not ok: salah.append((par, key))
            dibanding += 1
        b.close()
    print('kasus dibandingkan', dibanding, '| ditolak antarmuka (tak layak)', ditolak, '| selisih', len(salah), '| galat halaman', len(galat))
    assert not salah and not galat, (salah[:3], galat[:3])

if __name__ == '__main__':
    main()
