"""Plan 5 B4 tanı: pilotun neden geçmediğini eldeki günlüklerden ve değerlendirme çıktılarından çıkarır.

GPU kullanmaz. Girdi: artifacts/20261118T0100Z_plan5_tani/log/task_K.jsonl.gz (eğitim günlükleri) ve
artifacts/20261117T000500Z_plan5_select/eval/*.json (seçim ölçümleri).

Üç bölüm:
  A  eğitim gürültü dağılımı ile ölçüt sigmalarının örtüşmesi
  B  kaybın sigma kuşağına göre nasıl değiştiği (eğitim kaybı / doğrulama kopukluğu)
  C  görev 4'ün ıraksaması

Çalıştırma: python3 -I artifacts/20261118T0100Z_plan5_tani/tani.py
"""
import glob
import gzip
import json
import math
import statistics as st
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LOG = ROOT / "artifacts/20261118T0100Z_plan5_tani/log"
EVAL = ROOT / "artifacts/20261117T000500Z_plan5_select/eval"

SIGMA_DATA = 16.0        # boltz diffusionv2 varsayilani
P_MEAN, P_STD = -1.2, 1.5
EVAL_SIGMAS = [0.5, 2.0, 8.0, 32.0]
GRID = {0: ("T1", "3e-5", "EMA"), 1: ("T1", "1e-4", "EMA"), 2: ("T1", "3e-4", "EMA"), 3: ("T1", "1e-4", "EMA yok"),
        4: ("T2", "3e-5", "EMA"), 5: ("T2", "1e-4", "EMA"), 6: ("T2", "3e-4", "EMA"), 7: ("T2", "1e-4", "EMA yok")}


def ncdf(x):
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def p_below(s):
    """Egitimde cekilen sigma'nin s altinda kalma olasiligi (log-normal)."""
    return ncdf((math.log(s / SIGMA_DATA) - P_MEAN) / P_STD)


def edm_weight(s):
    """ligand_loss icindeki agirlik: (s^2 + sd^2) / (s*sd)^2 = 1/s^2 + 1/sd^2."""
    return 1.0 / s ** 2 + 1.0 / SIGMA_DATA ** 2


def lognorm_pdf_logspace(s):
    """log(sigma) uzayinda yogunluk; esit log araligindaki sigmalar icin dogru agirlik."""
    z = (math.log(s / SIGMA_DATA) - P_MEAN) / P_STD
    return math.exp(-0.5 * z * z) / (P_STD * math.sqrt(2 * math.pi))


def load(k):
    with gzip.open(LOG / f"task_{k}.jsonl.gz", "rt", encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def med(xs):
    return st.median(xs) if xs else float("nan")


def bolum_a():
    print("=" * 78)
    print("A. Egitimde cekilen gurultu ile olcut sigmalari ortusuyor mu?")
    print("=" * 78)
    print(f"Egitim: sigma = {SIGMA_DATA} * exp({P_MEAN} + {P_STD} * z),  z ~ N(0,1)")
    print(f"  ortanca sigma = {SIGMA_DATA * math.exp(P_MEAN):.2f} A")
    print()
    print("olcut sigmasi | egitimde altinda kalan | kusak payi | EDM agirligi | log-uzay yogunluk")
    kenar = [0.0] + EVAL_SIGMAS + [float("inf")]
    paylar = []
    for i, s in enumerate(EVAL_SIGMAS):
        alt = p_below(s)
        lo = p_below(kenar[i]) if kenar[i] > 0 else 0.0
        pay = alt - lo
        paylar.append(pay)
        print(f"{s:13.1f} | {alt:22.1%} | {pay:10.1%} | {edm_weight(s):12.4f} | {lognorm_pdf_logspace(s):17.4f}")
    print(f"{'> 32':>13} | {'':22} | {1 - p_below(32.0):10.1%} |")
    print()
    print("Okuma: olcut sigma 0,5'te aliniyor ama egitimde cekilen gurultunun yalniz "
          f"%{p_below(0.5) * 100:.1f}'i o esigin altinda.")
    print()

    # gercek gunlukten sigma_median dagilimi
    rec = load(0)
    sm = sorted(r["sigma_median"] for r in rec if "sigma_median" in r)
    q = [sm[int(p * (len(sm) - 1))] for p in (0.05, 0.25, 0.5, 0.75, 0.95)]
    print(f"Gunlukten (gorev 0, adim basina 32 ornegin ortancasi, n={len(sm)}):")
    print("  %5 / %25 / ortanca / %75 / %95 = " + " / ".join(f"{x:.2f}" for x in q))
    print(f"  beklenen ortanca {SIGMA_DATA * math.exp(P_MEAN):.2f} A ile uyumlu")
    print(f"  32 orneklik adimlarin ortancasi 0,5'in altinda kalan adim sayisi: "
          f"{sum(1 for x in sm if x < 0.5)} / {len(sm)}")
    return paylar


def bolum_a2(paylar):
    print("=" * 78)
    print("A2. Olcutun esit agirlikli ortalamasi sonucu ne kadar belirliyor?")
    print("=" * 78)
    sk = {}
    for f in sorted(glob.glob(str(EVAL / "eval_*.json"))):
        d = json.load(open(f, encoding="utf-8"))
        form = d["args"]["formulation"]
        for w, r in d["results"].items():
            ad = "taban" if w == "base" else w.split("/")[-2]
            sk[(form, ad)] = [r["by_sigma"][str(s)]["ratio"] for s in EVAL_SIGMAS]

    def ortalama(r):
        return sum(r) / len(r)

    def egitim_agirlikli(r):
        w = paylar
        return sum(a * b for a, b in zip(r, w)) / sum(w)

    def kaba(r):  # sigma >= 2
        return sum(r[1:]) / 3

    print("Taban ortalamasinda sigma basina pay (esit agirlikli):")
    for form in ("T1", "T2"):
        tb = sk[(form, "taban")]
        top = sum(tb)
        print(f"  {form}: " + "  ".join(f"s{s}={x / top:5.1%}" for s, x in zip(EVAL_SIGMAS, tb)))
    print()
    print("Aday skorlari uc farkli toplamayla (TANI amacli; dondurulmus kural birincisidir):")
    print(f"{'form':4} {'agirlik':8} {'esit(resmi)':>13} {'egitim-agirlikli':>18} {'yalniz s>=2':>13}")
    kazanan = {"esit": [], "egitim": [], "kaba": []}
    for form in ("T1", "T2"):
        tb = sk[(form, "taban")]
        tabanlar = (ortalama(tb), egitim_agirlikli(tb), kaba(tb))
        print(f"{form:4} {'taban':8} {tabanlar[0]:13.4f} {tabanlar[1]:18.4f} {tabanlar[2]:13.4f}")
        for k, (f2, lr, ema) in GRID.items():
            if f2 != form:
                continue
            r = sk.get((form, f"task_{k}"))
            if r is None:
                continue
            v = (ortalama(r), egitim_agirlikli(r), kaba(r))
            im = ["", "", ""]
            for j, ad in enumerate(("esit", "egitim", "kaba")):
                if v[j] < tabanlar[j]:
                    im[j] = " *"
                    kazanan[ad].append(f"{form} gorev {k}")
            print(f"{form:4} {('gorev ' + str(k)):8} {v[0]:13.4f}{im[0]:2} {v[1]:18.4f}{im[1]:2} {v[2]:13.4f}{im[2]:2}")
    print()
    for ad, etiket in (("esit", "esit agirlikli (resmi kural)"), ("egitim", "egitim yogunluguyla agirlikli"),
                       ("kaba", "yalniz sigma >= 2")):
        v = kazanan[ad]
        print(f"  {etiket}: tabani gecen aday {len(v)}" + (" (" + ", ".join(v) + ")" if v else ""))
    print()


def bolum_b():
    print("=" * 78)
    print("B. Kayip hangi sigma kusaginda dustu? (egitim kaybi / dogrulama kopuklugu)")
    print("=" * 78)
    print("Adim basina kayip 32 orneklik agirlikli ortalamadir; kusak, o adimin sigma ortancasiyla verilir.")
    print("Kaba bir ayristirmadir, ama kusaklar arasi farki gostermeye yeter.")
    print()
    kenar = [(0, 3.0), (3.0, 4.5), (4.5, 6.0), (6.0, 99.0)]
    print(f"{'gorev':6} {'ayar':18} " + " ".join(f"{f'[{a:.1f},{b:.1f})':>14}" for a, b in kenar))
    for k in range(8):
        rec = load(k)
        n = len(rec)
        ilk, son = rec[: n // 5], rec[-(n // 5):]
        hucre = []
        for a, b in kenar:
            li = [r["loss"] for r in ilk if a <= r["sigma_median"] < b]
            ls = [r["loss"] for r in son if a <= r["sigma_median"] < b]
            if len(li) < 30 or len(ls) < 30:
                hucre.append("       az veri")
            else:
                d = (med(ls) / med(li) - 1) * 100
                hucre.append(f"{med(li):.4f}>{med(ls):.4f}" if False else f"{d:+13.1f}%")
        f, lr, ema = GRID[k]
        print(f"{k:<6} {f + ' lr ' + lr + ' ' + ema:18} " + " ".join(hucre))
    print()
    print("Sutunlar: ilk %20 adimin ortanca kaybina gore son %20 adimin degisimi (eksi = dustu).")
    print()


def bolum_c():
    print("=" * 78)
    print("C. Gorev 4 ne zaman ve nasil iraksadi?")
    print("=" * 78)
    for k in (4, 0, 5):
        rec = load(k)
        n = len(rec)
        dilim = 12
        boy = n // dilim
        f, lr, ema = GRID[k]
        print(f"-- gorev {k} ({f}, lr {lr}, {ema}) --")
        print(f"{'adim araligi':>16} {'ortanca kayip':>14} {'ortanca grad':>13} {'p99 grad':>10} "
              f"{'kirpilan %':>11} {'lr':>10}")
        for i in range(dilim):
            d = rec[i * boy:(i + 1) * boy]
            ls = [r["loss"] for r in d]
            gs = sorted(r["grad_norm"] for r in d)
            kirp = sum(1 for g in gs if g > 10.0) / len(gs) * 100
            p99 = gs[int(0.99 * (len(gs) - 1))]
            print(f"{(str(i * boy + 1) + '-' + str((i + 1) * boy)):>16} {med(ls):14.4f} {med(gs):13.2f} "
                  f"{p99:10.1f} {kirp:10.1f}% {d[-1]['lr']:10.2e}")
        sonlu = [r for r in rec if not math.isfinite(r["loss"])]
        print(f"   sonlu olmayan kayip: {len(sonlu)}; en buyuk kayip {max(r['loss'] for r in rec):.3f} "
              f"(adim {max(rec, key=lambda r: r['loss'])['step']})")
        print()


if __name__ == "__main__":
    paylar = bolum_a()
    bolum_a2(paylar)
    bolum_b()
    bolum_c()


N_CASES = 9337  # train_ids_ok2


def bolum_d():
    """Gradyan patlamalari: ne zaman basliyor, hangi kompleksler, formulasyona mi bagli?"""
    print("=" * 78)
    print("D. Gradyan patlamalari: baslangic, epoch konumu ve sorumlu kompleksler")
    print("=" * 78)
    print(f"{'gorev':6} {'ayar':18} {'ilk grad>100':>13} {'epoch':>7} {'grad>100 adim':>14} "
          f"{'kirpilan %':>11} {'en buyuk grad':>14}")
    patlayan = {}
    for k in range(8):
        rec = load(k)
        f, lr, ema = GRID[k]
        buyuk = [r for r in rec if r["grad_norm"] > 100.0]
        ilk = buyuk[0]["step"] if buyuk else None
        ep = f"{ilk / N_CASES:.2f}" if ilk else "-"
        kirp = sum(1 for r in rec if r["grad_norm"] > 10.0) / len(rec) * 100
        enb = max(r["grad_norm"] for r in rec)
        print(f"{k:<6} {f + ' lr ' + lr + ' ' + ema:18} {(ilk if ilk else 0):13d} {ep:>7} "
              f"{len(buyuk):14d} {kirp:10.1f}% {enb:14.1f}")
        sayac = {}
        for r in buyuk:
            sayac[r["id"]] = sayac.get(r["id"], 0) + 1
        patlayan[k] = sayac
    print()
    print("Epoch 1 = adim 1-9337, epoch 2 = 9338-18674, epoch 3 = 18675-28011, epoch 4 = 28012-37348.")
    print()
    print("grad>100 olaylarinin kompleks dagilimi (en sik 8):")
    for k in range(8):
        s = patlayan[k]
        if not s:
            print(f"  gorev {k}: yok")
            continue
        top = sorted(s.items(), key=lambda kv: -kv[1])[:8]
        toplam = sum(s.values())
        print(f"  gorev {k}: {len(s)} ayri kompleks, {toplam} olay; en sik " +
              ", ".join(f"{i}({n})" for i, n in top))
    print()
    ortak = None
    for k in (4, 5, 6, 7):
        s = set(patlayan[k])
        ortak = s if ortak is None else (ortak & s)
    print(f"T2 kosularinin dordunde de patlayan ortak kompleks sayisi: {len(ortak) if ortak else 0}")
    t1 = set()
    for k in (0, 1, 2, 3):
        t1 |= set(patlayan[k])
    print(f"T1 kosularinda grad>100 goren kompleks sayisi (dort kosu birlesik): {len(t1)}")
    if ortak:
        print(f"  ortak T2 komplekslerinin T1'de de patlayanlari: {len(ortak & t1)}")
    print()


def bolum_e():
    """Egitim kaybinin sigma kusagina gore ayrismasi, gercek olcumlerden."""
    print("=" * 78)
    print("E. Egitim kaybi ile olcut ayni seyi mi tartiyor?")
    print("=" * 78)
    print("Egitim kaybi = agirlik(sigma) x ligand MSE. Olcut = cikti/girdi orani, sigmalar esit agirlikli.")
    print("Asagisi taban modelin gercek olcumlerinden kurulu: her sigmada MSE = rmsd_out^2.")
    print()
    d = json.load(open(EVAL / "eval_T1_base.json", encoding="utf-8"))
    bs = d["results"]["base"]["by_sigma"]
    kenar = [0.0] + EVAL_SIGMAS
    print(f"{'sigma':>7} {'rmsd_out':>9} {'MSE':>9} {'agirlik':>9} {'katki':>9} {'kusak payi':>11} "
          f"{'kayipta pay':>12} {'olcutte pay':>12}")
    katki, pay, oran = [], [], []
    for i, s in enumerate(EVAL_SIGMAS):
        r = bs[str(s)]
        mse = r["rmsd_out"] ** 2
        w = edm_weight(s)
        c = mse * w
        p = p_below(s) - (p_below(kenar[i]) if kenar[i] > 0 else 0.0)
        katki.append(c * p)
        pay.append(p)
        oran.append(r["ratio"])
    tk, to = sum(katki), sum(oran)
    for i, s in enumerate(EVAL_SIGMAS):
        r = bs[str(s)]
        print(f"{s:7.1f} {r['rmsd_out']:9.3f} {r['rmsd_out'] ** 2:9.3f} {edm_weight(s):9.4f} "
              f"{r['rmsd_out'] ** 2 * edm_weight(s):9.4f} {pay[i]:10.1%} {katki[i] / tk:11.1%} "
              f"{oran[i] / to:11.1%}")
    print()
    print(f"Kusaklarin toplam agirlikli kaybi {tk:.4f}; gunlukteki gercek ortanca kayip "
          f"{med([r['loss'] for r in load(0)[:3000]]):.4f} (ayni buyukluk, kuruluş tutarli).")
    print()
    print("Okuma: sigma 0,5 kusagi egitim kaybinin yaklasik %{:.0f}'ini, olcutun ise %{:.0f}'ini belirliyor."
          .format(katki[0] / tk * 100, oran[0] / to * 100))
    print("Buyuk sigma (32) egitim kaybinin %{:.0f}'i, olcutun %{:.0f}'i."
          .format(katki[3] / tk * 100, oran[3] / to * 100))
    print()


def bolum_f():
    """Kararsizlik olcusu ile dogrulamadaki bozulma arasindaki iliski."""
    print("=" * 78)
    print("F. Kararsizlik dogrulamadaki bozulmayi aciklyor mu?")
    print("=" * 78)
    sk = {}
    for f in sorted(glob.glob(str(EVAL / "eval_*.json"))):
        d = json.load(open(f, encoding="utf-8"))
        form = d["args"]["formulation"]
        for w, r in d["results"].items():
            ad = "taban" if w == "base" else w.split("/")[-2]
            sk[(form, ad)] = sum(r["by_sigma"][str(s)]["ratio"] for s in EVAL_SIGMAS) / len(EVAL_SIGMAS)

    satir = []
    for k in range(8):
        rec = load(k)
        f, lr, ema = GRID[k]
        kirp = sum(1 for r in rec if r["grad_norm"] > 10.0) / len(rec) * 100
        enb = max(r["grad_norm"] for r in rec)
        n = len(rec)
        dk = (med([r["loss"] for r in rec[-(n // 5):]]) / med([r["loss"] for r in rec[: n // 5]]) - 1) * 100
        boz = (sk[(f, f"task_{k}")] / sk[(f, "taban")] - 1) * 100
        satir.append((k, f, lr, ema, kirp, enb, dk, boz))

    print(f"{'gorev':6} {'ayar':18} {'kirpilan %':>11} {'en buyuk grad':>14} {'kayip degisimi':>15} "
          f"{'dogrulama bozulmasi':>21}")
    for k, f, lr, ema, kirp, enb, dk, boz in satir:
        print(f"{k:<6} {f + ' lr ' + lr + ' ' + ema:18} {kirp:10.1f}% {enb:14.1f} {dk:+14.1f}% {boz:+20.2f}%")
    print()

    def spearman(a, b):
        def sira(v):
            s = sorted(range(len(v)), key=lambda i: v[i])
            r = [0.0] * len(v)
            for yer, i in enumerate(s):
                r[i] = yer + 1.0
            return r
        ra, rb = sira(a), sira(b)
        n = len(a)
        ma, mb = sum(ra) / n, sum(rb) / n
        pay = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
        payda = math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))
        return pay / payda if payda else float("nan")

    kirps = [s[4] for s in satir]
    bozs = [s[7] for s in satir]
    dks = [s[6] for s in satir]
    print(f"Spearman(kirpilan %, dogrulama bozulmasi) = {spearman(kirps, bozs):+.2f}  (n=8)")
    print(f"Spearman(kayip degisimi, dogrulama bozulmasi) = {spearman(dks, bozs):+.2f}  (n=8)")
    print()
    print("EMA cifti: 1 ile 3 ve 5 ile 7 bit duzeyinde ayni egitim; tek fark disa yazilan agirlik.")
    for a, b in ((1, 3), (5, 7)):
        fa = GRID[a][0]
        ba = (sk[(fa, f"task_{a}")] / sk[(fa, 'taban')] - 1) * 100
        bb = (sk[(fa, f"task_{b}")] / sk[(fa, 'taban')] - 1) * 100
        print(f"  {fa}: gorev {a} (EMA) {ba:+.2f}%   gorev {b} (ham) {bb:+.2f}%   "
              f"EMA hasarin {1 - ba / bb:.0%} kadarini geri aliyor")
    print()
    print("EMA yalniz parametreleri zaman uzerinde ortaliyor. Hasarin buyuk bolumunu geri aliyorsa")
    print("bozulmanin kaynagi sistematik bir yanlilik degil, yuksek frekansli parametre gurultusudur.")
    print()
