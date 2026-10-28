"""Plan 5 Görev 2 duman koşusu günlük çözümlemesi (salt okuma). Kullanım: ft_gunluk_cozumle.py train_log.jsonl"""
import json
import statistics as st
import sys

rows = [json.loads(line) for line in open(sys.argv[1], encoding="utf-8")]
rows = [r for r in rows if "loss" in r]
SD = 16.0
for r in rows:
    s = r["sigma_median"]
    r["w"] = (s * s + SD * SD) / ((s * SD) ** 2)  # EDM ağırlığı (çokluk 2 için sigma_median yaklaşık)
    r["raw"] = r["loss"] / r["w"]


def stats(name, xs):
    print(f"  {name:30s} ortanca {st.median(xs):9.4f}  ortalama {st.mean(xs):9.4f}  azami {max(xs):10.4f}")


print("== 1) kayıp: ağırlıklı (eğitilen) ve ağırlıksız (loss / EDM ağırlığı, yaklaşık)")
for tag, sl in (("ilk 40 adım", rows[:40]), ("son 40 adım", rows[-40:])):
    stats(tag + " ağırlıklı", [r["loss"] for r in sl])
for tag, sl in (("ilk 40 adım", rows[:40]), ("son 40 adım", rows[-40:])):
    stats(tag + " ağırlıksız", [r["raw"] for r in sl])

print("\n== 2) en büyük 5 ağırlıklı kayıp")
for r in sorted(rows, key=lambda r: -r["loss"])[:5]:
    print(f"  adım {r['step']:3d} {r['id']:5s} kayıp {r['loss']:8.3f}  sigma {r['sigma_median']:8.3f}  "
          f"ham {r['raw']:8.3f}  grad {r['grad_norm']:8.1f}  n_lig {r['n_lig']}")

print("\n== 3) kompleks başına boyut ve görüldüğü adımlar (duraklama adım 61-80 aralığında)")
first = {}
by = {}
for r in rows:
    first.setdefault(r["id"], r)
    by.setdefault(r["id"], []).append(r["step"])
print("  kimlik n_atom n_lig n_sym  ilk adımlar")
for pid, r0 in sorted(first.items(), key=lambda kv: -kv[1]["n_atom"]):
    print(f"  {pid:6s} {r0['n_atom']:6d} {r0['n_lig']:5d} {r0['n_sym']:5d}  {by[pid][:8]}")

print("\n== 4) sigma dağılımı (log-normal; beklenen ortanca sigma_data*exp(P_mean) = %.2f)" % (16 * 2.718281828 ** -1.2))
ss = sorted(r["sigma_median"] for r in rows)
print("  p10 %.2f  p50 %.2f  p90 %.2f" % (ss[len(ss) // 10], st.median(ss), ss[9 * len(ss) // 10]))

big = [r for r in rows if r["grad_norm"] > 100]
print(f"\n== 5) grad_norm > 100: {len(big)}/{len(rows)} adım ->",
      [(r["step"], round(r["grad_norm"]), round(r["sigma_median"], 2)) for r in big])
print("   (kırpma eşiği 10: bu adımlarda güncelleme kırpıldı)")
