"""Uji silang syarat komposisi opsional pada algos.py.

Tiap kasus (kumpulan acak 20-40 karakter, M, beta, karakter terkunci, wajib elemen, bonus elemen minimal,
larangan karakter/elemen) diselesaikan Brute Force, Runut-balik, Branch & Bound, dan Greedy, lalu dibandingkan
dengan pemeriksa terpisah (enumerasi semua tim penuh tanpa memakai fungsi kelayakan atau skor di algos.py).
Jalankan: python uji_syarat.py   (sekitar 2-3 menit)
"""
import itertools, random, json, os
import algos as A

df = A.load(); N = len(df)
EL = sorted(e for e in set(df.element) if e != 'None')
SEED = 20261130

def pemeriksa(pool, M, beta, lock, req, rmin, k=4):
    ikt = [df.ikt.iloc[d] for d in pool]; el = [df.element.iloc[d] for d in pool]; s5 = [df.rarity.iloc[d] == 5 for d in pool]
    pos = {d: i for i, d in enumerate(pool)}; L = [pos[d] for d in lock]
    rest = [i for i in range(len(pool)) if i not in set(L)]
    best = None
    for c in itertools.combinations(rest, k - len(L)):
        T = L + list(c)
        if sum(s5[i] for i in T) > M: continue
        cnt = {}
        for i in T:
            if el[i] != 'None': cnt[el[i]] = cnt.get(el[i], 0) + 1
        if any(cnt.get(e, 0) < n for e, n in req): continue
        R = sum(1 for v in cnt.values() if v >= 2)
        if R < rmin: continue
        sc = sum(ikt[i] for i in T) + beta * R
        if best is None or sc > best[0] + 1e-15: best = (sc, tuple(sorted(pool[i] for i in T)))
    return best

def layak(team, M, lock, req, rmin, ban):
    if len(set(team)) != 4 or sum(df.rarity.iloc[d] == 5 for d in team) > M or not set(lock) <= set(team): return False
    if any(d in ban for d in team if d not in lock): return False
    cnt = {}
    for d in team:
        e = df.element.iloc[d]
        if e != 'None': cnt[e] = cnt.get(e, 0) + 1
    return all(cnt.get(e, 0) >= n for e, n in req) and sum(1 for v in cnt.values() if v >= 2) >= rmin

def kasus(rng, n):
    M = rng.choice([1, 2, 2, 3, 4]); beta = rng.choice([0, .05, .1, .2]); seed = rng.randint(1, 10**6)
    lock = rng.sample(range(N), rng.choice([0, 0, 1, 2, 3]))
    els = rng.sample(EL, rng.choice([0, 0, 1, 2])); req = [(e, rng.choice([1, 2])) for e in els]
    if sum(x for _, x in req) > 4: req = req[:1]
    rmin = rng.choice([0, 0, 1, 2])
    ban = rng.sample(range(N), rng.choice([0, 0, 3, 8])); ban_elem = rng.sample(EL, rng.choice([0, 0, 1]))
    ban = [b for b in ban if b not in lock]
    lock = [l for l in lock if df.element.iloc[l] not in ban_elem]
    p, pool = A.make_problem(df, n=n, seed=seed, M=M, beta=beta, lock=lock, ban=ban, ban_elem=ban_elem, req=req, rmin=rmin)
    return dict(n=n, seed=seed, M=M, beta=beta, lock=lock, req=req, rmin=rmin, ban=ban, ban_elem=ban_elem), p, pool

def jalankan(p, pool):
    out = {}
    for nm, f in [('BF', A.brute_force), ('BT', A.backtracking), ('BB', A.branch_and_bound), ('G', A.greedy)]:
        sc, team, _ = f(p)
        out[nm] = (sc, None if team is None else tuple(sorted(pool[i] for i in team)))
    return out

def main():
    # 1. Tanpa syarat, hasil harus sama dengan results.json
    R = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results.json')))
    p, pool = A.make_problem(df)
    for nm, f, key in [('Branch & Bound', A.branch_and_bound, 'Branch & Bound'), ('Runut-balik', A.backtracking, 'Runut-balik')]:
        sc, team, info = f(p)
        assert abs(sc - R['e1'][key]['score']) < 1e-9 and info['nodes'] == R['e1'][key]['nodes'], nm
    print('bawaan sama dengan results.json: OK')
    # 2. Kasus acak melawan pemeriksa terpisah
    rng = random.Random(SEED); salah = []; st = dict(kasus=0, tak_layak=0, greedy_kosong=0, greedy_optimal=0, greedy_kurang=0)
    for n in [20, 25, 30, 40]:
        for _ in range(110):
            par, p, pool = kasus(rng, n); o = pemeriksa(pool, par['M'], par['beta'], par['lock'], par['req'], par['rmin'])
            r = jalankan(p, pool); st['kasus'] += 1
            if o is None:
                st['tak_layak'] += 1
                if any(r[x][0] is not None for x in ['BF', 'BT', 'BB']): salah.append((par, 'tim untuk kasus tak layak'))
                continue
            for x in ['BF', 'BT', 'BB']:
                sc, team = r[x]
                if sc is None or abs(sc - o[0]) > 1e-9 or not layak(team, par['M'], par['lock'], par['req'], par['rmin'], set(par['ban'])):
                    salah.append((par, x))
            gs, gt = r['G']
            if gt is None: st['greedy_kosong'] += 1
            else:
                if gs > o[0] + 1e-9 or not layak(gt, par['M'], par['lock'], par['req'], par['rmin'], set(par['ban'])): salah.append((par, 'G'))
                st['greedy_optimal' if abs(gs - o[0]) < 1e-9 else 'greedy_kurang'] += 1
    print(st)
    # 3. Data lengkap: tiga algoritma eksak harus sama
    for _ in range(4):
        par, p, pool = kasus(rng, 123); r = jalankan(p, pool); s = [r[x][0] for x in ['BF', 'BT', 'BB']]
        ok = all((a is None) == (s[0] is None) and (a is None or abs(a - s[0]) < 1e-9) for a in s)
        print('data lengkap', 'sama' if ok else 'BEDA', s[0])
        if not ok: salah.append((par, 'data lengkap'))
    print('SELISIH:', len(salah)); assert not salah, salah[:3]

if __name__ == '__main__':
    main()
