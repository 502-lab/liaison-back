"""draw.sh가 부르는 ERD 보기 만들기(README 3장). tbls 카탈로그 JSON을 받아 Liam에 줄 JSON을 만든다.

  erd_views.py one   <카탈로그> <결과> <영역 DBML|""> <버전|""> <ko|"">   영역 하나·버전 하나 고르기와 --ko
  erd_views.py check <views.json> <docs/erd>                             묶음 검사: project.dbml을 뺀 DBML이 모두 한 묶음에 한 번씩
  erd_views.py site  <카탈로그> <views.json> <docs/erd> <결과 폴더>       개발 서버 /docs/ 화면의 보기 JSON(전체·묶음·버전 구간)
  erd_views.py index <views.json> <보기 JSON 폴더> <화면 폴더> <커밋> <만든 시각>   목차 페이지(index.html)
"""
import copy
import glob
import html
import json
import os
import re
import sys

STUB_PREFIX = "외부_"
STUB_NOTE = "아직 이 폴더에 설계가 없는 다른 영역의 표입니다. 연결 위치만 보여 주려고 그림에서 붙인 자리표시입니다(DBML에 없음)."
FIXED_COLUMNS = {"id": "고유 번호", "organization_id": "학원", "created_at": "만든 시각", "updated_at": "바꾼 시각"}


def bare(name):
    return name[len("public."):] if name.startswith("public.") else name


def cut(text, marks):
    end = len(text)
    for mark in marks:
        i = text.find(mark)
        if i != -1:
            end = min(end, i)
    return text[:end].strip()


def version(table):
    m = re.search(r" · v(\d+\.\d+)", table.get("comment") or "")
    return m.group(1) if m else ""


def vtuple(v):
    a, b = v.split(".")
    return int(a), int(b)


def load(path):
    schema = json.load(open(path, encoding="utf-8"))
    # 표가 하나도 없는 DB(마이그레이션 전)면 tbls가 목록 대신 null을 준다.
    schema["tables"], schema["relations"] = schema.get("tables") or [], schema.get("relations") or []
    for t in schema["tables"]:
        t["name"] = bare(t["name"])
        for item in t.get("constraints", []) + t.get("indexes", []):
            for key in ("table", "referenced_table"):
                if key in item:
                    item[key] = bare(item[key])
    for r in schema["relations"]:
        r["table"], r["parent_table"] = bare(r["table"]), bare(r["parent_table"])
    return schema


def dbml_tables(path):
    return set(re.findall(r"^Table (\w+) \{$", open(path, encoding="utf-8").read(), re.M))


def pick(schema, focus):
    """고른 표 + 그 표가 가리키는 표만 남긴다. 선은 고른 표에서 나가는 것만 둔다."""
    schema = copy.deepcopy(schema)
    tables, relations = schema["tables"], schema["relations"]
    keep = focus | {r["parent_table"] for r in relations if r["table"] in focus}
    schema["tables"] = [t for t in tables if t["name"] in keep]
    for t in schema["tables"]:
        t["constraints"] = [
            c for c in t.get("constraints", [])
            if c.get("type") != "FOREIGN KEY" or (t["name"] in focus and c.get("referenced_table") in keep)
        ]
    schema["relations"] = [r for r in relations if r["table"] in focus]
    return schema, keep


def add_stubs(schema):
    """칸 note의 '[외부] `표.칸`'을 보고, 카탈로그에 아직 없는 표를 자리표시 표로 붙인다(학원 칸은 너무 많아 뺌).
    그 영역의 DBML이 들어와 표가 생기면 자리표시는 저절로 사라진다."""
    names = {t["name"] for t in schema["tables"]}
    stubs, added = {}, 0
    for t in list(schema["tables"]):
        for c in t["columns"]:
            m = re.search(r"\[외부\]\s*`([a-z_]+)\.", c.get("comment") or "")
            if not m or c["name"] == "organization_id" or m.group(1) in names:
                continue
            sname = STUB_PREFIX + m.group(1)
            if sname not in stubs:
                stubs[sname] = {
                    "name": sname, "type": "BASE TABLE", "comment": STUB_NOTE,
                    "columns": [{"name": "id", "type": "uuid", "nullable": False, "comment": "자리표시"}],
                    "indexes": [],
                    "constraints": [{"name": sname + "_pkey", "type": "PRIMARY KEY", "def": "PRIMARY KEY (id)",
                                     "table": sname, "referenced_table": "", "columns": ["id"]}],
                }
            fk = "FOREIGN KEY (%s) REFERENCES %s(id)" % (c["name"], sname)
            schema["relations"].append({
                "table": t["name"], "columns": [c["name"]], "cardinality": "zero_or_more",
                "parent_table": sname, "parent_columns": ["id"],
                "parent_cardinality": "zero_or_one" if c.get("nullable") else "exactly_one", "def": fk,
            })
            t.setdefault("constraints", []).append({
                "name": "%s_%s_ext_fkey" % (t["name"], c["name"]), "type": "FOREIGN KEY", "def": fk,
                "table": t["name"], "referenced_table": sname, "columns": [c["name"]], "referenced_columns": ["id"],
            })
            added += 1
    schema["tables"].extend(stubs.values())
    return added


def korean(schema, other=frozenset(), other_label="", stub_names=None):
    """표는 '[v1.0·가칭] 한글 이름 · 코드 이름', 칸은 '한글 이름 · 코드 이름'.
    표보다 나중 버전에 더하는 칸은 앞에 '[v1.3부터]'를 붙인다. 관계·제약·인덱스의 이름도 같이 바꾼다.
    other: 고른 표가 가리키는 바깥 표('[다른 영역]' 등을 앞에 붙임). 돌려주는 값: '[vX부터]' 칸 수."""
    stub_names = stub_names or {}
    tables, relations = schema["tables"], schema["relations"]
    tmap, cmap, later_count = {}, {}, 0
    for t in tables:
        code, note, v = t["name"], t.get("comment", "") or "", version(t)
        cmap[code] = {}
        if code.startswith(STUB_PREFIX):
            real = code[len(STUB_PREFIX):]
            tmap[code] = "%s (외부·설계 전) · %s" % (stub_names.get(real, real), real)
            cmap[code] = {c["name"]: c["name"] for c in t["columns"]}
            continue
        tags = ([f"v{v}"] if v else []) + (["가칭"] if re.search(r" · 가칭(\.| ·|$)", note) else [])
        name = cut(note, ["(", " · ", ". "])
        label = f"{name} · {code}" if name else code
        label = f"[{'·'.join(tags)}] {label}" if tags else label
        tmap[code] = (f"[{other_label}] " if code in other and other_label else "") + label
        for c in t["columns"]:
            cnote = c.get("comment", "") or ""
            cname = FIXED_COLUMNS.get(c["name"]) or ("" if cnote.startswith("→") else cut(cnote, [". ", "(", " → ", " · "]))
            later = re.match(r"^[^.]+\. v(\d+\.\d+) ·", cnote)
            prefix = f"[v{later.group(1)}부터] " if later and later.group(1) != v else ""
            later_count += 1 if prefix else 0
            cmap[code][c["name"]] = f"{prefix}{cname} · {c['name']}" if cname else c["name"]

    def cols(table, names):
        return [cmap.get(table, {}).get(n, n) for n in names]

    for t in tables:
        code = t["name"]
        for c in t["columns"]:
            c["name"] = cmap[code][c["name"]]
        for item in t.get("constraints", []) + t.get("indexes", []):
            if "columns" in item:
                item["columns"] = cols(code, item["columns"])
            ref = item.get("referenced_table")
            if ref:
                item["referenced_columns"] = cols(ref, item.get("referenced_columns", []))
                item["referenced_table"] = tmap.get(ref, ref)
            if "table" in item:
                item["table"] = tmap.get(item["table"], item["table"])
        t["name"] = tmap[code]
    for r in relations:
        r["columns"], r["parent_columns"] = cols(r["table"], r["columns"]), cols(r["parent_table"], r["parent_columns"])
        r["table"], r["parent_table"] = tmap.get(r["table"], r["table"]), tmap.get(r["parent_table"], r["parent_table"])
    return later_count


def dump(schema, path):
    json.dump(schema, open(path, "w", encoding="utf-8"), ensure_ascii=False)


def cmd_one(src, dst, area_file, ver, ko):
    schema = load(src)
    if area_file or ver:
        focus = {t["name"] for t in schema["tables"]}
        if area_file:
            focus &= dbml_tables(area_file)
        if ver:
            focus = {t["name"] for t in schema["tables"]
                     if t["name"] in focus and (version(t) == ver or version(t).startswith(ver + "."))}
        if not focus:
            sys.exit("고른 표가 없습니다")
        schema, keep = pick(schema, focus)
        print(f"고른 표 {len(focus)}개 + 가리키는 다른 표 {len(keep - focus)}개")
    if ko:
        korean(schema)
    dump(schema, dst)


def read_views(path):
    return json.load(open(path, encoding="utf-8"))


def cmd_check(views_path, erd_dir):
    views = read_views(views_path)
    files = sorted(os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(erd_dir, "*.dbml")))
    files = [f for f in files if f != "project"]
    listed = [f for g in views["groups"] for f in g["files"]]
    errors = []
    for f in files:
        n = listed.count(f)
        if n != 1:
            errors.append(f"{f}.dbml이 views.json 묶음에 {n}번 들어 있습니다. 한 묶음에 한 번만 넣어 주세요.")
    for f in sorted(set(listed) - set(files)):
        errors.append(f"views.json 묶음의 {f}에 맞는 docs/erd/{f}.dbml이 없습니다.")
    slugs = [v["slug"] for v in [views["all"]] + views["groups"] + views["versions"]]
    for s in sorted({s for s in slugs if slugs.count(s) > 1}):
        errors.append(f"views.json의 slug {s}가 겹칩니다.")
    for s in slugs:
        if not re.fullmatch(r"[a-z0-9-]+", s) or s == "en":
            errors.append(f"views.json의 slug {s}는 영어 소문자·숫자·-만 쓰고 'en'은 쓰지 않습니다.")
    if errors:
        sys.exit("\n".join(errors))
    print(f"묶음 검사 통과: DBML {len(files)}개, 묶음 {len(views['groups'])}개")


def cmd_site(src, views_path, erd_dir, out_dir):
    views = read_views(views_path)
    full = load(src)
    real = [t for t in full["tables"]]
    ext_lines = add_stubs(full)
    stub_names = views.get("external_names", {})
    all_names = {t["name"] for t in full["tables"]}
    real_names = {t["name"] for t in real}

    plan = [(views["all"], all_names, "")]
    for g in views["groups"]:
        names = set()
        for f in g["files"]:
            names |= dbml_tables(os.path.join(erd_dir, f + ".dbml"))
        plan.append((g, names & real_names, "다른 영역"))
    for v in views["versions"]:
        lo, hi = vtuple(v["min"]), vtuple(v["max"])
        names = {t["name"] for t in real if version(t) and lo <= vtuple(version(t)) <= hi}
        plan.append((v, names, "다른 버전"))

    os.makedirs(out_dir, exist_ok=True)
    rows, later_count = [], 0
    for view, focus, label in plan:
        if not focus:
            sys.exit(f"보기 {view['slug']}에 고른 표가 없습니다(views.json을 확인해 주세요)")
        if view is views["all"]:
            schema, keep = copy.deepcopy(full), all_names
        else:
            schema, keep = pick(full, focus)
        dump(schema, os.path.join(out_dir, view["slug"] + ".en.json"))
        other = {n for n in keep - focus if not n.startswith(STUB_PREFIX)}
        n_later = korean(schema, other, label, stub_names)
        if view is views["all"]:
            later_count = n_later
        dump(schema, os.path.join(out_dir, view["slug"] + ".ko.json"))
        rows.append({"slug": view["slug"], "own": len(focus & real_names), "tables": len(schema["tables"]),
                     "lines": len(schema["relations"])})

    def vcount(test):
        return sum(1 for t in real if version(t) and test(vtuple(version(t))))
    stats = {
        "tables": len(real),
        "v10": vcount(lambda v: v == (1, 0)),
        "v1x": vcount(lambda v: v[0] == 1 and v[1] > 0),
        "v23": vcount(lambda v: v[0] >= 2),
        "provisional": sum(1 for t in real if re.search(r" · 가칭(\.| ·|$)", t.get("comment") or "")),
        "external_lines": ext_lines,
        "later_columns": later_count,
        "stubs": len(all_names - real_names),
    }
    json.dump({"views": rows, "stats": stats}, open(os.path.join(out_dir, "summary.json"), "w", encoding="utf-8"),
              ensure_ascii=False)
    with open(os.path.join(out_dir, "slugs.txt"), "w", encoding="utf-8") as f:
        f.write("".join(r["slug"] + "\n" for r in rows))
    print("보기 %d개: %s" % (len(rows), ", ".join(r["slug"] for r in rows)))


def chip(name):
    ko, _, code = name.rpartition(" · ")
    ko = ko or code
    m = re.match(r"(\[다른 (영역|버전)\] )?(\[(v[\d.]+)?(·?가칭)?\] )?(.*)", ko)
    other, ver, prov, label = m.group(1), m.group(4), m.group(5), m.group(6)
    cls = " ext" if "(외부·설계 전)" in label else (" other" if other else "")
    if prov:
        cls += " prov"
    v = '<b class="v">%s</b>' % html.escape(ver) if ver else ""
    title = code + (" · 이름 가칭" if prov else "")
    return '<span class="chip%s" title="%s">%s%s</span>' % (cls, html.escape(title), v, html.escape(label))


def cmd_index(views_path, views_dir, site_dir, commit, built_at):
    views = read_views(views_path)
    summary = json.load(open(os.path.join(views_dir, "summary.json"), encoding="utf-8"))
    rows = {r["slug"]: r for r in summary["views"]}
    st = summary["stats"]

    def card(view, wide=False):
        r = rows[view["slug"]]
        slug = html.escape(view["slug"])
        chips = ""
        if not wide:
            data = json.load(open(os.path.join(views_dir, view["slug"] + ".ko.json"), encoding="utf-8"))
            chips = "".join(chip(t["name"]) for t in data["tables"])
        links = ('<a class="go" href="%s/?showMode=ALL_FIELDS">열기 →</a>'
                 '<a class="sub" href="%s/?showMode=KEY_ONLY">연결 칸만</a>'
                 '<a class="sub" href="en/%s/?showMode=ALL_FIELDS">코드 이름만</a>') % (slug, slug, slug)
        return ('<section class="card%s"><div class="top"><h2>%s</h2><span class="n">표 %d · 선 %d</span></div>'
                '<p>%s</p><div class="chips">%s</div><div class="act">%s</div></section>') % (
            " wide" if wide else "", html.escape(view["title"]), r["own"], r["lines"],
            html.escape(view["desc"]), chips, links)

    stats = [("표", st["tables"]), ("v1.0", st["v10"]), ("v1.1~1.3", st["v1x"]), ("v2·v3", st["v23"]),
             ("이름 가칭", st["provisional"]), ("다른 파트로 가는 선", st["external_lines"])]
    stat_html = "".join('<div class="st"><b>%d</b><span>%s</span></div>' % (n, html.escape(k)) for k, n in stats)
    page = PAGE % {
        "lead": html.escape("docs/erd의 설계 DBML(커밋 %s)로 만든 그림입니다. 만든 시각 %s UTC." % (commit, built_at)),
        "stats": stat_html,
        "all": card(views["all"], wide=True),
        "groups": "".join(card(g) for g in views["groups"]),
        "versions": "".join(card(v) for v in views["versions"]),
        "later": st["later_columns"],
    }
    open(os.path.join(site_dir, "index.html"), "w", encoding="utf-8").write(page)
    print("목차:", os.path.join(site_dir, "index.html"))


PAGE = """<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Liaison ERD · 설계</title><style>
:root{--bg:#141414;--panel:#1f1f1f;--line:#2e2e2e;--text:#ececec;--mute:#9a9a9a;--acc:#1ded83;--ext:#f5b84a;--oth:#8fb8ff}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:15px/1.6 -apple-system,"Apple SD Gothic Neo","Noto Sans KR",sans-serif}
main{max-width:1080px;margin:0 auto;padding:40px 16px 64px}h1{font-size:26px;margin:0 0 6px}.lead{color:var(--mute);margin:0 0 20px}
h3.sec{font-size:15px;color:var(--mute);margin:28px 0 10px;font-weight:600}
.stats{display:flex;flex-wrap:wrap;gap:10px;margin-bottom:8px}.st{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:10px 14px;min-width:110px}
.st b{display:block;font-size:22px;font-variant-numeric:tabular-nums}.st span{color:var(--mute);font-size:13px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(320px,100%%),1fr));gap:14px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:18px;display:flex;flex-direction:column;gap:8px}
.card.wide{grid-column:1/-1;border-color:#2f5d45}.top{display:flex;justify-content:space-between;align-items:baseline;gap:8px}
h2{font-size:18px;margin:0}.n{color:var(--mute);font-size:13px;white-space:nowrap}p{margin:0;color:#cfcfcf;font-size:14px}
.chips{display:flex;flex-wrap:wrap;gap:5px}.chip{font-size:12.5px;line-height:1.4;background:#262626;border:1px solid var(--line);border-radius:6px;padding:2px 7px;color:#d8d8d8}
.chip .v{font:600 11px ui-monospace,Menlo,monospace;color:var(--mute);margin-right:5px}.chip.prov{border-style:dashed}
.chip.ext{color:var(--ext);border-color:#5a4520}.chip.other{color:var(--oth);border-color:#2b3f63}
.act{margin-top:auto;display:flex;flex-wrap:wrap;gap:14px;align-items:center;padding-top:6px}
a.go{background:var(--acc);color:#0b0b0b;text-decoration:none;font-weight:600;border-radius:8px;padding:7px 14px}a.sub{color:var(--acc);font-size:14px}
.legend{margin-top:28px;background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px 18px}.legend h3{margin:12px 0 6px;font-size:15px}.legend h3:first-child{margin-top:0}
.legend ul{margin:0;padding-left:18px;color:#cfcfcf;font-size:14px}.legend b{color:var(--text)}.e{color:var(--ext)}.o{color:var(--oth)}
</style></head><body><main>
<h1>Liaison ERD · 설계</h1>
<p class="lead">%(lead)s</p>
<div class="stats">%(stats)s</div>
<h3 class="sec">한 장으로</h3><div class="grid">%(all)s</div>
<h3 class="sec">영역별</h3><div class="grid">%(groups)s</div>
<h3 class="sec">버전별 · 언제 만드는 표인지</h3><div class="grid">%(versions)s</div>
<div class="legend"><h3>이름 읽는 법</h3><ul>
<li>표 이름은 <b>[버전] 한글 이름 · 코드 이름</b>입니다. 예: [v1.0·가칭] 위탁 문서 동의 · organization_agreements</li>
<li><b>가칭</b>은 아직 용어집에 확정되지 않은 이름입니다(목차에서 점선 테두리). 해당 WBS 설계 때 확정합니다.</li>
<li>칸 이름은 <b>한글 이름 · 코드 이름</b>입니다. 한글 이름은 DBML 설명의 첫 마디에서 자동으로 뽑아 어색한 곳이 있을 수 있습니다. 전체 설명은 표를 누르면 오른쪽에 나옵니다.</li>
<li>칸 이름 앞의 <b>[v1.3부터]</b>는 표보다 나중 버전에 더하는 칸입니다(모두 비워도 되는 칸으로 더함). %(later)d개가 있습니다.</li>
<li><b>고유 번호 · id</b>는 그 표의 한 줄마다 붙는 번호이고, <b>_id로 끝나는 칸</b>은 다른 표의 번호를 가리켜 두 표를 잇는 칸입니다.</li>
</ul><h3>그림 기호</h3><ul>
<li>열쇠 = 고유 번호, 사슬 = 다른 표와 잇는 칸, 채운 마름모 = 꼭 채우는 칸, 빈 마름모 = 비워도 되는 칸</li>
<li>선 끝이 <b>여러 갈래</b>인 쪽은 '여러 줄', <b>동그라미</b>가 있는 쪽은 '없을 수도 있음'입니다. 예: 동의서 버전 하나에 동의 기록이 여러 줄 달립니다.</li>
</ul><h3>빠져 있는 것</h3><ul>
<li><span class="e">(외부·설계 전)</span>이 붙은 표는 아직 설계가 없는 다른 파트의 표입니다. 연결 위치만 보여 주려고 그림에서 붙인 자리표시입니다.</li>
<li><span class="o">[다른 영역]·[다른 버전]</span>이 붙은 표(목차에서 파란색)는 그 묶음의 표가 가리키는 바깥 표입니다.</li>
<li>거의 모든 표에 있는 <b>organization_id → 학원</b> 선은 너무 많아 그리지 않았습니다.</li>
</ul><h3>조작</h3><ul>
<li>처음에는 전체가 한 화면에 들어오게 작게 열립니다. 확대하거나 표를 누르면 읽기 좋습니다. 위쪽 검색(⌘K)으로 표를 찾습니다.</li>
<li>아래 막대의 show에서 표 이름만 / 연결 칸만 / 칸 전부를 바꾸고, 격자 버튼으로 배치를 다시 맞춥니다. 표는 끌어서 옮길 수 있습니다.</li>
</ul></div></main></body></html>
"""

if __name__ == "__main__":
    cmd, args = (sys.argv[1], sys.argv[2:]) if len(sys.argv) > 1 else ("", [])
    commands = {"one": (cmd_one, 5), "check": (cmd_check, 2), "site": (cmd_site, 4), "index": (cmd_index, 5)}
    if cmd not in commands or len(args) != commands[cmd][1]:
        sys.exit(__doc__)
    commands[cmd][0](*args)
