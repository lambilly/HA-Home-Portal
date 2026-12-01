import re, glob, yaml
from collections import Counter
from fontTools.ttLib import TTFont

class L(yaml.SafeLoader): pass
L.add_multi_constructor("!", lambda l, s, n: l.construct_scalar(n) if isinstance(n, yaml.ScalarNode)
                        else (l.construct_sequence(n, True) if isinstance(n, yaml.SequenceNode)
                              else l.construct_mapping(n, True)))

files = glob.glob("ui_ha_home_portal/*.yaml") + glob.glob("ha/*.yaml") + ["ha-home-portal.yaml", "board/es3c35p.yaml"]
bad = 0
for f in files:
    try:
        yaml.load(open(f, encoding="utf-8").read(), Loader=L)
    except Exception as e:
        print("YAML FAIL", f, str(e)[:180]); bad += 1
print("[1] YAML:", "OK" if not bad else "%d failed" % bad)

defs, refs = set(), {}
for f in files:
    s = open(f, encoding="utf-8").read()
    defs |= set(re.findall(r"^\s*-?\s*id:\s*([A-Za-z_][A-Za-z0-9_]*)", s, re.M))
    for r in re.findall(r"id\(([A-Za-z_][A-Za-z0-9_]*)\)", s):
        refs.setdefault(r, set()).add(f)
missing = {k: v for k, v in refs.items() if k not in defs}
print("[2] id: %d defs / %d refs / %d missing" % (len(defs), len(refs), len(missing)))
for k, v in sorted(missing.items()):
    print("    MISSING", k, "<-", ",".join(v))

pc = open("ui_ha_home_portal/page_climate.yaml", encoding="utf-8").read()
uc = open("ui_ha_home_portal/ui_common.yaml", encoding="utf-8").read()
fy = open("ui_ha_home_portal/fonts.yaml", encoding="utf-8").read()

print("[3] 旧 label 残留:", pc.count("detail_climate_temp_label"), "(应为0)")
print("[4] 新 id 出现: temp_num=%d(定义1+脚本2+onload1=4) roomtemp=%d(定义1+刷新1=2)" %
      (pc.count("detail_climate_temp_num"), pc.count("detail_climate_roomtemp") + uc.count("detail_climate_roomtemp")))
print("[5] 新字体: 定义=%s 引用=%s" % ("id: ui_font_temp_big" in fy, "ui_font_temp_big" in pc))
print("[6] 模式键: cool=%d heat=%d dry=%d turn_off=%d" %
      (pc.count('"hvac_mode\\":\\"cool'),
       pc.count("heat"), pc.count("dry"), pc.count("climate/turn_off")))

start = fy.find("glyphs: &mdi_glyphs"); end = fy.find("- file:", start)
seg = fy[start:end]
codes = re.findall(r"\\U000F([0-9A-Fa-f]{4,5})", seg)
c = Counter(x.upper() for x in codes)
print("[7] 白名单 %d 码点, 重复 %s, F058E=%s" % (len(c), {k: v for k, v in c.items() if v > 1}, "F058E" in c))

f = TTFont("fonts/materialdesignicons-webfont.ttf"); cm = f.getBestCmap(); rev = {}
for cp, g in cm.items(): rev.setdefault(g, []).append(cp)
ok = 0xF058E in rev.get("water-percent", [])
print("[8] water-percent 码点核验:", ok)

used = set(x.upper() for x in re.findall(r"\\U000F([0-9A-Fa-f]{4,5})",
          pc + uc + open("ui_ha_home_portal/page_light.yaml", encoding="utf-8").read()
          + open("ui_ha_home_portal/page_home.yaml", encoding="utf-8").read()
          + open("ui_ha_home_portal/page_scene.yaml", encoding="utf-8").read()
          + open("ui_ha_home_portal/page_music.yaml", encoding="utf-8").read()
          + open("ui_ha_home_portal/page_overview.yaml", encoding="utf-8").read()
          + open("ha-home-portal.yaml", encoding="utf-8").read()
          + open("board/es3c35p.yaml", encoding="utf-8").read()))
print("[9] 全部用到的码点均在白名单:", used <= c, sorted(used - c) or "")

# ℃/当前室温/除湿/关机 中文字覆盖
for ch in "当前室温除湿关机制冷制热设定":
    assert ch in fy or ch in open("ui_ha_home_portal/fonts.yaml", encoding="utf-8").read()
print("[10] 中文覆盖: OK")
