"""Adil hiz olcumu, surum 2 (ilk olcum 20261018T191000Z, baska bir ajanin 12-16 iscili deneyleriyle es zamanli kostugu icin gecersiz).
Ek: baslangicta 1 dk yuk ortalamasi > 2 ise durur; kosu boyunca her 30 s /proc/loadavg ve en cok CPU kullanan surecler kaydedilir.
 (ayni makine: kullanicinin dizustu bilgisayari, WSL; her gorev tek CPU cekirdegine sabitlenir).
Yontemler: kite-judge 2.0.0 dock --engine rust --threads 1 (KITE motoru, Vina, H2 ozellikleri; ic sureler dock_result.json'dan),
GNINA 1.3.3 F2 komutuyla iki kipte: yalniz CPU (--no_gpu) ve GPU acik (uretimdeki gibi).
Orneklem: birincil kumeden hazirlik basarili 60 vaka, rng 20261018, tohum 20261201.
Evre 1: 8 isci, her isci bir vakanin kite-judge ve GNINA CPU kosusunu rastgele sirayla ayni cekirdekte kosar.
Evre 2: GNINA GPU tek isciyle sirayla (tek GPU paylasilmasin diye). Bilimsel cikti degerlendirilmez; yalniz sure.
Not: yerel kite-judge ciktilari TRUBA konteyneriyle bayt duzeyinde ayni degildir (farkli ortam); hiz olcumu icin kullanilir."""
import json, os, random, subprocess, sys, time, zlib, statistics as st
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

K = Path('/mnt/c/Users/Zekeriya/YandexDisk/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE')
WORK = Path.home() / 'kite_wsl/work'
OUT = WORK / '20261019T053000Z_local_timing_v2'
ART = K / 'artifacts/20261019T053000Z_fair_timing_v2'
BUNDLE = WORK / '20261010T190500Z_bench_f2_prep/truba_bundle/cases'
GNINA = Path.home() / 'kite_wsl/bin/gnina-1.3.3/gnina'
RUNTIME = json.load(open(WORK / '20261011T031647Z_bench_f2_gnina_local/runtime.json'))
SEED = 20261201
N_CASES, WORKERS = 60, 8
CPUS = [0, 2, 4, 6, 8, 10, 12, 14]  # her isciye ayri mantiksal CPU


def gnina_cmd(case, dest, gpu):
    box = json.load(open(case / 'box.json'))
    cmd = [str(GNINA), '-r', str(case / 'receptor.pdbqt'), '-l', str(case / 'query.sdf')]
    for lab, key in (('center', 'center_A'), ('size', 'size_A')):
        for ax, v in zip('xyz', box[key]):
            cmd += [f'--{lab}_{ax}', str(v)]
    cmd += ['--exhaustiveness', '8', '--num_modes', '9', '--seed', str(SEED), '--cpu', '1']
    if not gpu:
        cmd += ['--no_gpu']
    return cmd + ['-o', str(dest / 'out.sdf'), '--log', str(dest / 'gnina.log')]


def run(cmd, env, cpu, log):
    t = time.perf_counter()
    with open(log, 'w') as f:
        rc = subprocess.run(['taskset', '-c', str(cpu)] + cmd, env=env, stdout=f, stderr=subprocess.STDOUT).returncode
    return rc, time.perf_counter() - t


def case_job(args):
    w, ident, methods = args
    cpu = CPUS[w % len(CPUS)]
    base = OUT / 'bench' / ident
    base.mkdir(parents=True, exist_ok=True)
    env1 = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1')
    kenv = dict(env1, PYTHONPATH=str(K / 'package'), KITE_JUDGE_RUNTIME=str(K / 'package/runtime.wsl.json'))
    genv = dict(env1, LD_LIBRARY_PATH=RUNTIME['ld_library_path'])
    jobs = {
        'kite_judge': (lambda: [str(Path.home() / 'kite_wsl/venv/bin/python'), '-m', 'kite_judge', 'dock', '--prepared',
                                str(BUNDLE / ident), '--out', str(base / 'kj/dock'), '--seed', str(SEED), '--threads', '1',
                                '--engine', 'rust'], kenv),
        'gnina_cpu': (lambda: gnina_cmd(BUNDLE / ident, base / 'g_cpu', False), genv),
        'gnina_gpu': (lambda: gnina_cmd(BUNDLE / ident, base / 'g_gpu', True), genv),
    }
    (base / 'g_cpu').mkdir(exist_ok=True); (base / 'g_gpu').mkdir(exist_ok=True)
    order = [m for m in jobs if m in methods]; random.Random(zlib.crc32(ident.encode())).shuffle(order)
    rec = dict(pdb_id=ident, cpu=cpu, order=order)
    for m in order:
        mk, env = jobs[m]
        rc, wall = run(mk(), env, cpu, base / f'{m}.log')
        rec[m] = dict(rc=rc, wall_s=round(wall, 2))
    if 'kite_judge' not in methods:
        return rec
    try:
        d = json.load(open(base / 'kj/dock/dock_result.json'))
        rec['kite_judge'].update(d.get('timings') or {}, n_kite=d.get('n_kite'), n_vina=d.get('n_vina'))
    except Exception as e:
        rec['kite_judge']['error'] = type(e).__name__
    return rec


import threading
LOAD = []
def _sample(stop):
    while not stop.is_set():
        try:
            la = open('/proc/loadavg').read().split()[:3]
            top = subprocess.run(['ps', '-eo', 'pcpu,comm', '--sort=-pcpu'], capture_output=True, text=True).stdout.splitlines()[1:8]
            LOAD.append(dict(t=round(time.time(), 1), load=la, top=[x.strip() for x in top]))
        except Exception:
            pass
        stop.wait(30)


def main():
    ART.mkdir(parents=True, exist_ok=True)
    la1 = float(open('/proc/loadavg').read().split()[0])
    pre = subprocess.run(['ps', '-eo', 'pcpu,etime,cmd', '--sort=-pcpu'], capture_output=True, text=True).stdout.splitlines()[:15]
    (ART / 'baslangic_yuk.json').write_text(json.dumps(dict(load1=la1, ps=pre), indent=1))
    if la1 > 2.0:
        raise SystemExit(f'E_MAKINE_MESGUL: yuk {la1}')
    stop = threading.Event(); th = threading.Thread(target=_sample, args=(stop,), daemon=True); th.start()
    rows = [json.loads(l) for l in open(K / 'artifacts/20261018T092758Z_bench_f3_stageB_primary/study/rows_B.jsonl')]
    ok_ids = sorted({r['pdb_id'] for r in rows if r['arm'] == 'h2' and r['status'] == 'ok'})
    ok_ids = [i for i in ok_ids if (BUNDLE / i / 'box.json').exists()]
    ids = sorted(random.Random(20261018).sample(ok_ids, N_CASES))
    t0 = time.time()
    with ThreadPoolExecutor(WORKERS) as ex:
        recs = list(ex.map(case_job, [(w, i, ('kite_judge', 'gnina_cpu')) for w, i in enumerate(ids)]))
    t1 = time.time()
    gpu = [case_job((0, i, ('gnina_gpu',))) for i in ids]
    for r, g in zip(recs, gpu):
        r['gnina_gpu'] = g['gnina_gpu']
    stop.set(); th.join(5)
    json.dump(LOAD, open(ART / 'yuk_izleme.json', 'w'), indent=1)
    json.dump(recs, open(ART / 'timing_rows.json', 'w'), indent=1)

    def col(m, k='wall_s'):
        return [r[m][k] for r in recs if r[m].get('rc') == 0 and r[m].get(k) is not None]

    summ = dict(n_cases=len(ids), workers=WORKERS, cpus=CPUS, seed=SEED, evre1_s=round(t1 - t0, 1), evre2_s=round(time.time() - t1, 1),
                machine=subprocess.run(['bash', '-c', "lscpu | grep 'Model name'"], capture_output=True, text=True).stdout.strip())
    for name, vals in (('KITE_H2_hatti_toplam', col('kite_judge')), ('KITE_motoru_H0', col('kite_judge', 'kite_s')),
                       ('Vina_havuz_icin', col('kite_judge', 'vina_s')), ('H2_ozellik_hesabi', col('kite_judge', 'feat_s')),
                       ('GNINA_yalniz_CPU', col('gnina_cpu')), ('GNINA_GPU_acik', col('gnina_gpu'))):
        if vals:
            v = sorted(vals)
            summ[name] = dict(n=len(v), median=round(st.median(v), 1), mean=round(st.mean(v), 1),
                              p90=round(v[int(0.9 * (len(v) - 1))], 1))
    loads = [float(x['load'][0]) for x in LOAD]
    summ['yuk_1dk'] = dict(n=len(loads), median=round(st.median(loads), 2) if loads else None, max=max(loads) if loads else None)
    summ['hatalar'] = {m: sum(1 for r in recs if r[m].get('rc') != 0) for m in ('kite_judge', 'gnina_cpu', 'gnina_gpu')}
    json.dump(summ, open(ART / 'timing_summary.json', 'w'), indent=1, ensure_ascii=False)
    print(json.dumps(summ, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    main()
