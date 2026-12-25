"""Sırayı konu çeşitliliğine göre yeniden dizer: aynı konu grubu en az GAP post arayla.
Yeni post eklerken KONU sözlüğüne grubunu yaz, sonra: python3 sirala.py"""
import json
GAP = 6
GRUP = {"tedarikci": "A-10 C-05 B-14 E-09 F-01 G-08", "dolandirici": "E-01 D-06", "odeme": "D-05 G-06",
        "maliyet": "C-09 D-01 E-06 C-01", "vergi": "A-03 A-18 E-08", "kalite": "B-10 A-11 F-02 G-04",
        "belge": "E-05 C-06 B-13 A-24 F-05 G-01", "lojistik": "B-04 A-20 D-04 A-04 B-03 F-03 G-02 G-09",
        "termin": "D-02 C-15 E-02", "panel": "A-08 C-13 A-12", "marka": "B-05 A-06 A-19 B-09 B-11 B-12 A-21",
        "cta": "A-09 B-15", "kultur": "E-03 E-07 A-16 A-22 F-04", "cin": "E-04 E-10", "etkilesim": "B-07 D-03",
        "sozlesme": "G-03 G-10", "uretim": "G-05", "ambalaj": "G-07"}
KONU = {i: g for g, ids in GRUP.items() for i in ids.split()}
ILK, SON = ["E-02"], ["B-15"]

k = json.load(open("kuyruk.json", encoding="utf8"))
done = [x for x in k if x["paylasildi"]]
kalan = [x for x in k if not x["paylasildi"]]
eksik = [x["id"] for x in kalan if x["id"] not in KONU]
assert not eksik, f"Konu grubu yok: {eksik}"
bas = [x for x in kalan if x["id"] in ILK]; son = [x for x in kalan if x["id"] in SON]
havuz = [x for x in kalan if x not in bas and x not in son]
out = done[-GAP:] + bas
say = lambda g: sum(1 for x in havuz if KONU.get(x["id"]) == g)
while havuz:
    for gap in range(GAP, -1, -1):
        yakin = {KONU.get(x["id"]) for x in out[-gap:]} if gap else set()
        # carousel'ler arası en az 4 post
        car_yakin = any(x.get("gorseller") for x in out[-4:])
        aday = [x for x in havuz if KONU[x["id"]] not in yakin and not (car_yakin and x.get("gorseller"))] or \
               [x for x in havuz if KONU[x["id"]] not in yakin]
        if aday: break
    sec = max(aday, key=lambda x: (say(KONU[x["id"]]), bool(x.get("gorseller")), x["id"][0] in "EFG", -havuz.index(x)))
    havuz.remove(sec); out.append(sec)
out = [x for x in out if not x["paylasildi"]] + son
k = done + out
for i, x in enumerate(k): x["sira"] = i + 1
json.dump(k, open("kuyruk.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
son_g, m = {}, 99
for i, x in enumerate(out):
    g = KONU[x["id"]]
    if g in son_g: m = min(m, i - son_g[g])
    son_g[g] = i
print(len(out), "post; aynı konu en yakın:", m, "post;", " ".join(x["id"] for x in out))
