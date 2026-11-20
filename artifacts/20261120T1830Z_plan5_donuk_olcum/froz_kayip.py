import gzip, json, statistics as st, math
ctl = [json.loads(l) for l in gzip.open("D:/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2/artifacts/20261118T0100Z_plan5_tani/log/task_6.jsonl.gz", "rt", encoding="utf-8") if l.strip()][:3600]
frz = [json.loads(l) for l in gzip.open("D:/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2/artifacts/20261120T150000Z_plan5_tani2/donuk_log.jsonl.gz", "rt", encoding="utf-8") if l.strip()]
frz = [r for r in frz if "grad_norm" in r]
print("kayit", len(ctl), len(frz))
print("pencere        kontrol_ortanca  donuk_ortanca  eslesik_log_oran_ortanca(donuk/kontrol)")
for lo, hi in ((1,200),(201,500),(501,1000),(1001,1500),(1501,2000),(2001,2500),(2501,3000),(3001,3600)):
    c=[r for r in ctl if lo<=r["step"]<=hi]; f=[r for r in frz if lo<=r["step"]<=hi]
    lr=[math.log(b["loss"]/a["loss"]) for a,b in zip(c,f) if a["loss"]>0 and b["loss"]>0]
    print(f"{lo:5d}-{hi:5d}   {st.median(r['loss'] for r in c):.4f}   {st.median(r['loss'] for r in f):.4f}   {math.exp(st.median(lr)):.3f}")
# donuk: ilk 200 ve son 720 ortanca kayip, sigma ortancasiyla ayni dagilimda
print("donuk ilk 200 ortanca kayip", round(st.median(r["loss"] for r in frz[:200]),4), "son 720", round(st.median(r["loss"] for r in frz[-720:]),4), "son 200", round(st.median(r["loss"] for r in frz[-200:]),4))
print("kontrol ilk 200", round(st.median(r["loss"] for r in ctl[:200]),4), "ilk 1000", round(st.median(r["loss"] for r in ctl[:1000]),4), "donuk ilk 1000", round(st.median(r["loss"] for r in frz[:1000]),4))
print("kayit anahtarlari", sorted(frz[0].keys()))
