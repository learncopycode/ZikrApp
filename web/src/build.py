"""Builds the single-page app. Run from this folder: python3 build.py
Tafsir folders (ik, mx, zkb, mxb) are read from ./tafsir or $TAFSIR_DIR."""
import json, gzip, base64, os
HERE = os.path.dirname(os.path.abspath(__file__))
TAF = os.environ.get("TAFSIR_DIR") or next((d for d in (os.path.join(HERE, "tafsir"), os.path.join(HERE, "..", "tafsir")) if os.path.isdir(d)), None)
# Without the tafsir folders, the already-compressed copy kept in tafsir_gz.json is used (same data, from a build).
SRC = "app.html" if os.path.exists(os.path.join(HERE, "app.html")) and not os.path.exists(os.path.join(HERE, "app5.html")) else "app5.html"
app = open(os.path.join(HERE, SRC), encoding="utf8").read()
r = lambda f: open(os.path.join(HERE, f), encoding="utf8").read()
j = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf8"))
dump = lambda v: json.dumps(v, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
gz = lambda b: base64.b64encode(gzip.compress(b, 9)).decode()
def one_per_tz(cities):   # the largest city of each time zone (and Makkah), for use before the full list is unzipped
    seen, out = set(), []
    for c in cities:
        if c[0] in ("Makkah", "Mecca") or c[4] not in seen: out.append(c); seen.add(c[4])
    return out
taf = ({ed: {s: gz(open(os.path.join(TAF, ed, f"{s}.json"), "rb").read()) for s in range(1, 115)} for ed in ("ik", "mx", "zkb", "mxb")}
       if TAF else json.load(open(os.path.join(HERE, "tafsir_gz.json"), encoding="utf8")))
def hisn_bn_corrected():
    """The Hisn al-Muslim Bangla with one change, at the app owner's request: Allahu Akbar is shown as "আল্লাহ মহান"
    (and "…অতীব বড়" for kabira as "…অতীব মহান"), the wording the book itself uses in duas 106 and 152, instead of
    "আল্লাহ সবচেয়ে বড়". Only in entries whose Arabic contains akbar."""
    import re as _re
    d = j("hisn_bn_app.json")
    ar = {"h" + e["n"]: e["arabic"] for e in j("hisn.json")}
    ar.update({x["id"]: x["arabic"] for x in j("hisn_virtues.json")})
    ar["t-allahuakbar"] = "اللهُ أكْبَر"
    boro = "\u09ac(?:\u09dc|\u09a1\u09bc)"
    for k, t in d["bn"].items():
        if "كبر" not in _re.sub(r"[\u064b-\u065f\u0670]", "", ar.get(k, "")): continue
        t = _re.sub("\u0986\u09b2\u09cd\u09b2\u09be\u09b9 \u09b8\u09ac\u099a\u09c7(?:\u09df|\u09af\u09bc)\u09c7 " + boro, "আল্লাহ মহান", t)   # আল্লাহ সবচেয়ে বড়, either way ় is stored
        t = _re.sub("\u0985\u09a4\u09c0\u09ac " + boro, "অতীব মহান", t)
        d["bn"][k] = t
    return json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()
parts = {
    "/*DATA*/": dump({"hisn": j("hisn.json"), "names": j("names.json"), "virtues": j("hisn_virtues.json"), "names_bn": j("names_bn.json")}),
    "/*REFLECTIONS*/": r("reflections.js"), "/*MORE*/": r("more_topics.js"),
    "/*SOURCES*/": r("sources.js"), "/*QURAN*/": r("quran.js"), "/*ART*/": r("art.js"),
    "/*HISN_BN_TITLES*/": dump(j("hisn_bn_titles.json")), "/*HADITH_BN*/": json.dumps(gz(open(os.path.join(HERE, "hadith_bn.json"), "rb").read())),
    "/*QURAN_BN*/": json.dumps(gz(open(os.path.join(HERE, "quran_bn.json"), "rb").read())),
    "/*TAFSIR_GZ*/": json.dumps(taf),
    "/*ADHAN_LIB*/": r("adhan.umd.min.js").replace("</", "<\\/").replace("//# sourceMappingURL=adhan.umd.min.js.map", ""),
    "/*CITIES_TZ*/": dump(one_per_tz(j("cities.json"))),
    "/*CITIES_GZ*/": json.dumps(gz(open(os.path.join(HERE, "cities.json"), "rb").read())),
    "/*HISN_BN_GZ*/": json.dumps(gz(hisn_bn_corrected())),
    "/*HADITH_LIB_GZ*/": json.dumps(gz(open(os.path.join(HERE, "hadith_lib.json"), "rb").read())),
    "/*ADHAN_MP3*/": base64.b64encode(open(os.path.join(HERE, "adhan.mp3"), "rb").read()).decode(),
}
out = app
for k, v in parts.items():
    assert out.count(k) == 1, k
    out = out.replace(k, v)
open(os.path.join(HERE, "zikr-counter.html"), "w", encoding="utf8").write(out)
open(os.path.join(HERE, "check.js"), "w", encoding="utf8").write(out[out.index("<script>") + 8:out.rindex("</script>")])
print(f"{len(out.encode()) / 1e6:.2f} MB")
