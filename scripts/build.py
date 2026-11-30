#!/usr/bin/env python3
"""Sinh README.md, docs/**/*.md, docs/index.html và prototype/index.html từ data/*.json.

Chạy:  python3 scripts/build.py --repo <user>/<repo>
Sửa lệnh CHỈ trong data/commands.json rồi chạy lại, đừng sửa tay file sinh ra.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser()
ap.add_argument("--repo", default="", help="user/repo, dùng cho link từ mindmap sang file .md")
args = ap.parse_args()

# Kiểm tra bí mật/IP trước khi đọc và sinh tài liệu.
secret_check = subprocess.run(
    [sys.executable, str(ROOT / "scripts/check_secrets.py")],
    capture_output=False,
)
if secret_check.returncode:
    sys.exit(secret_check.returncode)

data = json.loads((ROOT / "data/commands.json").read_text(encoding="utf-8"))
vi = json.loads((ROOT / "data/vi.json").read_text(encoding="utf-8"))
cases = json.loads((ROOT / "data/cases.json").read_text(encoding="utf-8"))
case_meta = json.loads((ROOT / "data/case_meta.json").read_text(encoding="utf-8"))
command_risk = json.loads((ROOT / "data/command_risk.json").read_text(encoding="utf-8"))
runbook_meta = json.loads((ROOT / "data/runbook_meta.json").read_text(encoding="utf-8"))
learn = json.loads((ROOT / "data/learn.json").read_text(encoding="utf-8"))
_all_case_ids = {c["id"] for c in cases}
for _m in learn["modules"]:
    for _l in _m["lessons"]:
        _md = _l["model"]
        _nids = {n["id"] for n in _md["nodes"]}
        _lids = {k["id"] for k in _md["links"]}
        for _k in _md["links"]:
            if _k["a"] not in _nids or _k["b"] not in _nids:
                sys.exit(f"LỖI: data/learn.json, bài '{_l['id']}': link '{_k['id']}' trỏ tới node không tồn tại.")
        for _s in _md["steps"]:
            _bad = [x for x in _s.get("on", []) + _s.get("fail", []) if x not in _nids] + [x for x in _s.get("flow", []) if x not in _lids]
            if _bad:
                sys.exit(f"LỖI: data/learn.json, bài '{_l['id']}', bước '{_s['t']}' dùng id không tồn tại: {_bad}")
        _miss = [x for x in _l.get("related", []) if x not in _all_case_ids]
        if _miss:
            print(f"CẢNH BÁO: data/learn.json, bài '{_l['id']}' liên kết case không tồn tại: {_miss}")
health_codes = json.loads((ROOT / "data/health_codes.json").read_text(encoding="utf-8"))
triage = json.loads((ROOT / "data/triage.json").read_text(encoding="utf-8"))
synonyms = json.loads((ROOT / "data/synonyms.json").read_text(encoding="utf-8"))
topics = json.loads((ROOT / "data/topics.json").read_text(encoding="utf-8"))
labels = json.loads((ROOT / "data/labels_vi.json").read_text(encoding="utf-8"))
TOPIC_IDS = {t["id"] for t in topics["topics"]}
case_ids = {c["id"] for c in cases if c.get("kind") != "runbook"}
if set(case_meta) != case_ids:
    sys.exit(f"LỖI: data/case_meta.json phải có đúng các case; thiếu={sorted(case_ids - set(case_meta))}, thừa={sorted(set(case_meta) - case_ids)}")
valid_case_groups = {"OSD", "MON", "PG", "RGW/S3", "Mạng", "VM & Container", "Storage & Backup", "Cluster & HA", "Nâng cấp & di chuyển", "Khác"}
valid_case_severities = {"Nghiêm trọng", "Cảnh báo", "Hướng dẫn"}
for case_id, meta in case_meta.items():
    if meta.get("group") not in valid_case_groups or meta.get("severity") not in valid_case_severities:
        sys.exit(f"LỖI: data/case_meta.json, case '{case_id}' có group/severity không hợp lệ.")

# Case Markdown/asset tuỳ chỉnh được nạp vào bộ nhớ trước khi docs/cases/
# được làm sạch, để build có thể khôi phục đúng bài và hình minh hoạ.
for c in cases:
    if c.get("markdown"):
        md = ROOT / c["markdown"]
        if not md.is_file():
            sys.exit(f"LỖI: case '{c['id']}' trỏ tới Markdown không tồn tại: {c['markdown']}")
        c["_markdown"] = md.read_text(encoding="utf-8")
    c["_attachments"] = {}
    for attachment in c.get("attachments", []):
        a = ROOT / attachment
        if not a.is_file():
            sys.exit(f"LỖI: case '{c['id']}' có file đi kèm không tồn tại: {attachment}")
        c["_attachments"][attachment] = a.read_bytes()


def bname(b):
    """Tên nhóm hiển thị (tiếng Việt nếu có). Tên file .md vẫn theo tên gốc để không gãy link."""
    return labels["branches"].get(b["id"]) or b["name"]


def sub_heading(name):
    v = labels["subs"].get(name)
    return f"{v} ({name})" if v and v != name else name
SIDES = {"left": ("proxmox", "Proxmox host"), "right": ("ceph", "Ceph")}


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def relpath(b, folder):
    num = int(re.sub(r"\D", "", b["id"]))
    return f"{folder}/{b['id'][0]}{num:02d}-{slug(b['name'])}.md"


def count(b):
    return sum(len(s["items"]) for s in b["subs"])


slugs = {}
all_cmds = set()
covered = 0
missing = []
for side, branches in data.items():
    for b in branches:
        slugs[b["id"]] = relpath(b, SIDES[side][0])
        for sub in b["subs"]:
            for it in sub["items"]:
                all_cmds.add(it["c"])
                if it["c"] in vi:
                    it["v"], it["k"] = vi[it["c"]]
                    covered += 1
                else:
                    missing.append(it["c"])
unknown = [c for c in vi if c not in all_cmds]
if unknown:
    print("CẢNH BÁO: vi.json có lệnh không khớp commands.json:", *unknown, sep="\n  ")
if missing:
    print("CẢNH BÁO: commands.json có lệnh thiếu mô tả tiếng Việt/từ khóa trong vi.json:", *missing, sep="\n  ")

for folder in ("proxmox", "ceph", "cases", "runbooks", "scripts", "diagrams"):
    p = ROOT / "docs" / folder
    shutil.rmtree(p, ignore_errors=True)
    p.mkdir(parents=True)
for sc in ("ceph", "pve"):
    (ROOT / "docs/cases" / sc).mkdir(parents=True, exist_ok=True)
scr_list = json.loads((ROOT / "data/scripts.json").read_text(encoding="utf-8"))
for sc_ in scr_list:
    sc_["code"] = (ROOT / "tools" / sc_["file"]).read_text(encoding="utf-8")

# ---- bài viết chuyên đề: Markdown viết tay trong docs/guides/, build không sinh lại ----
guides = json.loads((ROOT / "data/guides.json").read_text(encoding="utf-8"))
for g in guides:
    for key in ("id", "title", "scope", "summary", "tags", "file"):
        if not g.get(key):
            sys.exit(f"LỖI: data/guides.json, bài '{g.get('id', '?')}' thiếu trường '{key}'.")
    if not (ROOT / g["file"]).is_file():
        sys.exit(f"LỖI: data/guides.json trỏ tới file không tồn tại: {g['file']}")
    g["md"] = (ROOT / g["file"]).read_text(encoding="utf-8")
    for a in g.get("attachments", []):
        if not (ROOT / a).exists():
            sys.exit(f"LỖI: bài '{g['id']}' có file đi kèm không tồn tại: {a}")
registered = {g["file"] for g in guides}
for f in sorted((ROOT / "docs/guides").glob("*.md")):
    rel = f.relative_to(ROOT).as_posix()
    if not f.name.startswith("_") and rel not in registered:
        print(f"CẢNH BÁO: {rel} chưa khai báo trong data/guides.json nên không hiện trên mindmap và ô tìm kiếm.")
SCOPE_LABEL = {"ceph": "Ceph", "pve": "Proxmox cluster"}

# ---- chủ đề: nhóm lệnh khai báo trong topics.json, case/script/bài viết tự khai báo trường topics ----
for side, branches in data.items():
    for b in branches:
        if not set(topics["branches"].get(b["id"], [])) & TOPIC_IDS:
            print(f"CẢNH BÁO: nhóm {b['id']} chưa có chủ đề trong data/topics.json (branches).")
for fname, lst in (("cases.json", cases), ("scripts.json", scr_list), ("guides.json", guides)):
    for x in lst:
        bad = [t for t in x.get("topics", []) if t not in TOPIC_IDS]
        if not x.get("topics") or bad:
            print(f"CẢNH BÁO: data/{fname}, mục '{x['id']}' thiếu topics hoặc có chủ đề không tồn tại: {bad or '[]'}")


# ---- liên kết lệnh <-> case: so lệnh trong các bước của case với thư viện lệnh ----
def case_link(c, base):
    return f"{base}runbooks/{c['id']}.md" if c.get("kind") == "runbook" else f"{base}cases/{c['scope']}/{c['id']}.md"


patterns = []
for side, branches in data.items():
    for b in branches:
        for sub in b["subs"]:
            for it in sub["items"]:
                it["u"] = []
                for alt in it["c"].split(" / "):
                    alt = re.sub(r"\s*\[[^\]]*\]", "", alt).strip()
                    rx = "".join(r"\S+" if part.startswith("<") else re.escape(part) for part in re.split(r"(<[^>]+>)", alt))
                    patterns.append((re.compile("^" + rx + r"(?=$|\s|\|)"), len(re.sub(r"<[^>]+>", "", alt)), b["id"], it, alt))


def lookup(cmd):
    x = cmd.split("  #")[0].strip()
    best = max((p for p in patterns if p[0].match(x)), key=lambda p: p[1], default=None)
    if not best and len(x.split()) >= 2:
        # Lệnh trong case là phần đầu của lệnh thư viện (thư viện có thêm cờ): qm status <vmid> -> qm status <vmid> --verbose
        best = min((p for p in patterns if p[4].startswith(x + " ")), key=lambda p: p[1], default=None)
    return best


linked = total_case_cmds = 0
for c in cases:
    for st in c["steps"]:
        st["refs"] = []
        for cmd in st.get("cmds", []):
            total_case_cmds += 1
            hit = lookup(cmd)
            st["refs"].append(hit[2] if hit else None)
            if hit:
                linked += 1
                if c["id"] not in hit[3]["u"]:
                    hit[3]["u"].append(c["id"])
case_by_id = {c["id"]: c for c in cases}

# ---- từng file .md ----
for side, branches in data.items():
    folder, label = SIDES[side]
    for i, b in enumerate(branches):
        orig = f" · tên gốc: {b['name']}" if bname(b) != b["name"] else ""
        out = [f"# {b['id']} · {bname(b)}", "",
               f"[← Mục lục](../../README.md) · {label} · {count(b)} lệnh{orig}", "",
               "Ký hiệu: `[chỉ đọc]` chỉ xem trạng thái, không thay đổi hệ thống; `⚠ NGUY HIỂM` phá hủy hoặc ảnh hưởng dịch vụ; "
               "không ghi chú gì là lệnh có thay đổi cấu hình hoặc trạng thái, đọc kỹ trước khi chạy.", ""]
        nav = []
        if i > 0:
            pb = branches[i - 1]
            nav.append(f"[← {pb['id']} {bname(pb)}](../{slugs[pb['id']]})")
        if i < len(branches) - 1:
            nb = branches[i + 1]
            nav.append(f"[{nb['id']} {bname(nb)} →](../{slugs[nb['id']]})")
        if nav:
            out += [" · ".join(nav), ""]
        for s in b["subs"]:
            out += [f"## {sub_heading(s['name'])}", "", "```bash"]
            for it in s["items"]:
                tag = "⚠ NGUY HIỂM: " if it["d"] else "[chỉ đọc] " if it.get("r") else ""
                if it.get("v"):
                    out += [f"# {tag}{it['v']} | {it['p']}", f"# từ khóa: {it['k']}", it["c"], ""]
                else:
                    out += [f"# {tag}{it['p']}", it["c"], ""]
            out[-1] = "```"
            out.append("")
        used = []
        for s in b["subs"]:
            for it in s["items"]:
                used += [u for u in it["u"] if u not in used]
        if used:
            out += ["## Case và runbook dùng lệnh trong nhóm này", ""]
            out += [f"- [{case_by_id[u]['title']}]({case_link(case_by_id[u], '../')})" for u in used]
            out.append("")
        (ROOT / "docs" / slugs[b["id"]]).write_text("\n".join(out).rstrip() + "\n", encoding="utf-8")

# ---- case study / runbook .md ----
# ---- nạp file cấu hình (configs/) và sơ đồ (data/diagrams/) mà các bước tham chiếu ----
for c in cases:
    for st in c["steps"]:
        for f in st.get("files", []):
            f["code"] = (ROOT / "configs" / f["src"]).read_text(encoding="utf-8")
    for g in c.get("diagrams", []):
        g["svg"] = (ROOT / "data/diagrams" / g["src"]).read_text(encoding="utf-8")
        shutil.copy(ROOT / "data/diagrams" / g["src"], ROOT / "docs/diagrams" / g["src"])

for c in cases:
    rb = c.get("kind") == "runbook"
    if rb:
        o = [f"# {c['title']}", "", "[← Mục lục](../../README.md) · Runbook", "",
             f"**Mục tiêu:** {c['goal']}", "", f"**Điều kiện trước khi làm:** {c['prereq']}", "", "## Các bước", ""]
        o[8:8] = [x for g in c.get("diagrams", []) for x in (f"![{g['caption']}](../diagrams/{g['src']})", "")]
    else:
        o = [f"# {c['title']}", "", f"[← Mục lục](../../../README.md) · Case study {SCOPE_LABEL[c['scope']]}", "",
             f"**Triệu chứng:** {c['symptoms']}", "", f"**Nguyên nhân hay gặp:** {c['causes']}", "",
             "## Các bước xử lý", ""]
    for i, st in enumerate(c["steps"], 1):
        o += [f"{i}. {st['t']}", ""]
        if st["cmds"]:
            o += ["```bash"] + st["cmds"] + ["```", ""]
        for f in st.get("files", []):
            o += [f"**`{f['path']}`**", "", f"```{f.get('lang', '')}", f["code"].rstrip("\n"), "```", ""]
    if c.get("quick_reference"):
        o += ["## Tham khảo nhanh", ""]
        o += [f"- **{item['title']}:** {item['text']}" for item in c["quick_reference"]]
        o.append("")
    o += ["## Lưu ý", "", c["notes"], ""]
    if c.get("refs"):
        o += ["## Nguồn tham khảo", ""] + [f"- [{r['t']}]({r['u']})" for r in c["refs"]] + [""]
    o += [f"<!-- từ khóa: {c['tags']} -->"]
    dest = ROOT / "docs/runbooks" / f"{c['id']}.md" if rb else ROOT / "docs/cases" / c["scope"] / f"{c['id']}.md"
    if c.get("_markdown"):
        dest.write_text(c["_markdown"].rstrip() + "\n", encoding="utf-8")
    else:
        dest.write_text("\n".join(o) + "\n", encoding="utf-8")
    for attachment, content in c["_attachments"].items():
        target = ROOT / attachment
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)

# ---- script .md ----
for sc_ in scr_list:
    lang = "python" if Path(sc_["file"]).suffix == ".py" else "bash"
    o = [f"# {sc_['title']}", "", "[← Mục lục](../../README.md) · Script tiện ích", "",
         f"**Mục đích:** {sc_['goal']}", "", "## Cách dùng", "", "```bash"]
    o += [f"{u['c']}    # {u['d']}" for u in sc_["usage"]]
    o += ["```", "", f"File gốc: [`tools/{sc_['file']}`](../../tools/{sc_['file']})", "",
          "## Lưu ý", "", sc_["notes"], "", "## Mã nguồn", "", f"```{lang}", sc_["code"].rstrip("\n"), "```", "",
          f"<!-- từ khóa: {sc_['tags']} -->"]
    (ROOT / "docs/scripts" / f"{sc_['id']}.md").write_text("\n".join(o) + "\n", encoding="utf-8")

# ---- README ----
total = sum(count(b) for br in data.values() for b in br)
dang = sum(it["d"] for br in data.values() for b in br for s in b["subs"] for it in s["items"])
ngroups = sum(len(v) for v in data.values())
r = ["# Proxmox + Ceph command notes", "",
     f"Tài liệu cá nhân: {total} lệnh, {ngroups} nhóm. Lệnh có ⚠ ({dang} lệnh) là lệnh phá hủy hoặc "
     "ảnh hưởng dịch vụ, đọc kỹ trước khi chạy.", ""]
if args.repo:
    user, name = args.repo.split("/")
    r += [f"**Mindmap tương tác (lọc lệnh, mở thẳng từng mục):** https://{user}.github.io/{name}/", ""]
r += ["## Trạng thái dự án", "",
      "- Prototype đang ở Phase 2 pilot: backend chỉ đọc đã cài trên VM và chỉ gọi API khi operator chủ động yêu cầu.",
      "- Bản cập nhật này bổ sung chọn một host cụ thể, xem trạng thái/uptime và giờ boot ước tính; cần cập nhật backend + giao diện mới lên VM để dùng luồng đó.",
      "- URL/token/CA được cấu hình riêng trên VM, không lưu trong Git. Ứng dụng không chạy lệnh, reboot hoặc thay đổi cấu hình cluster.", ""]
r += ["## Cách tìm nhanh", "",
      "- Mới bắt đầu: mở mindmap, chọn lối đi theo nhu cầu (tìm lệnh, sửa lỗi Proxmox/Ceph, cấu hình network); mở case để đọc triệu chứng, nguyên nhân, các bước và lưu ý.",
      "- Tìm nội dung: gõ từ khóa tiếng Việt hoặc tiếng Anh vào ô tìm kiếm; truy vấn như `storage bị chậm` hoặc `VM crash` có thể hiện quy trình chẩn đoán ban đầu, lệnh đọc trạng thái và cách hiểu dấu hiệu. Mindmap tài liệu là trang tĩnh, không kết nối cluster.",
      "- Prototype chẩn đoán nội bộ: `prototype/` có thể yêu cầu backend riêng lấy snapshot PVE chỉ đọc khi người vận hành bấm nút. Cần VPN, xác thực, token giới hạn và triển khai theo `prototype/DEPLOYMENT.md`; không nhúng token vào trình duyệt.",
      "- Nhấn `/` để focus tìm kiếm, Enter để tới kết quả, Esc để xóa.",
      "- Tra cứu nhóm lệnh: mở nhóm theo chủ đề; bấm lệnh để copy. Các nhóm Proxmox và Ceph có nhãn màu riêng.",
      "- Mở nhanh qua URL: thêm `#B13` để tới nhóm lệnh (ví dụ RGW), hoặc `?q=scrub` để mở sẵn kết quả tìm kiếm.",
      "- Trên GitHub: nhấn `t` để tìm file theo tên, nhấn `/` để tìm trong repo (gõ `crush`, `radosgw-admin user`).",
      "- Lệnh có ⚠ hoặc hiển thị cảnh báo cần được đọc kỹ trước khi chạy trên cluster thật.", ""]
for sc in ("ceph", "pve"):
    r += [f"## Case study {SCOPE_LABEL[sc]} (lỗi và cách xử lý)", "", "| Sự cố | Triệu chứng |", "|---|---|"]
    for c in cases:
        if c["scope"] == sc and c.get("kind") != "runbook":
            r.append(f"| [{c['title']}](docs/cases/{sc}/{c['id']}.md) | {c['symptoms'].replace('|', '/')} |")
    r.append("")
r += ["## Runbook (quy trình thao tác từng bước)", "", "| Runbook | Mục tiêu |", "|---|---|"]
for c in cases:
    if c.get("kind") == "runbook":
        r.append(f"| [{c['title']}](docs/runbooks/{c['id']}.md) | {c['goal'].replace('|', '/')} |")
r.append("")
r += ["## Bài viết chuyên đề", "", "| Bài viết | Nội dung | File đi kèm |", "|---|---|---|"]
for g in guides:
    att = ", ".join(f"[`{Path(a).name}`]({a})" for a in g.get("attachments", [])) or "-"
    r.append(f"| [{g['title']}]({g['file']}) | {g['summary'].replace('|', '/')} | {att} |")
r.append("")
r += ["## Script tiện ích", "", "| Script | Mục đích |", "|---|---|"]
for sc_ in scr_list:
    r.append(f"| [{sc_['title']}](docs/scripts/{sc_['id']}.md) | {sc_['goal'].replace('|', '/')} |")
r.append("")
for side, branches in data.items():
    folder, label = SIDES[side]
    r += [f"## {label}", "", "| ID | Nhóm | Lệnh | Gồm |", "|---|---|---:|---|"]
    for b in branches:
        subs = ", ".join(labels["subs"].get(s["name"]) or s["name"] for s in b["subs"])
        r.append(f"| {b['id']} | [{bname(b)}](docs/{slugs[b['id']]}) | {count(b)} | {subs} |")
    r.append("")
r += ["## Thêm tài liệu mới: đặt ở đâu", "",
      "Chọn loại theo nội dung, mỗi loại có một chỗ cố định nên mindmap, ô tìm kiếm và README tự cập nhật sau khi build:", "",
      "| Nội dung mới | Đặt vào | Ghi chú |",
      "|---|---|---|",
      "| Một lệnh tra cứu | `data/commands.json` (nhóm, nhóm con) và `data/vi.json` (mô tả tiếng Việt, từ khóa) | Lệnh phá hủy/ảnh hưởng dịch vụ đặt `d: true`; lệnh chỉ xem, không thay đổi gì đặt `r: true` |",
      "| Một sự cố: triệu chứng, nguyên nhân, các bước xử lý | `data/cases.json` (`scope`: `pve` hoặc `ceph`, `topics`) | Ghi câu lỗi gốc vào `symptoms` để tìm được bằng cách dán lỗi |",
      "| Quy trình thao tác từng bước (nâng cấp, chuyển đổi, cấu hình) | `data/cases.json` với `kind: runbook` | Có `goal` và `prereq` |",
      "| Script tiện ích một file | mã nguồn trong `tools/`, thông tin trong `data/scripts.json` | |",
      "| Bài viết dài: mô hình, cơ chế, triển khai, double check, lỗi thường gặp, tùy biến | `docs/guides/<id>.md` và khai báo trong `data/guides.json`; file đi kèm (script, dashboard, cấu hình) để trong `tools/<id>/` | Bắt đầu từ mẫu `docs/guides/_TEMPLATE.md`; mục lục tự tách từ heading `##` và `###` |",
      "| Hướng dẫn chẩn đoán ban đầu theo mô tả tự nhiên | `data/triage.json` | Chỉ dùng lệnh chỉ đọc |", "",
      "Giúp người khác tìm được bài mới:", "",
      "- `tags` ghi cả cách nói tiếng Việt, thuật ngữ tiếng Anh và câu lỗi gốc người dùng hay gõ.",
      "- `topics` (case, runbook, script, bài viết) chọn 1 đến 3 chủ đề trong `data/topics.json` để hiện đúng khi lọc theo chủ đề; nhóm lệnh mới khai báo chủ đề ở `branches` trong cùng file.",
      "- Nhóm hoặc nhóm con mới: thêm tên tiếng Việt vào `data/labels_vi.json` (giữ tên gốc trong `commands.json` vì tên file `.md` sinh từ tên gốc).",
      "- Từ đồng nghĩa dùng chung (ví dụ `khởi động lại` = `reboot` = `restart`) thêm vào `data/synonyms.json`, không cần chép vào từng mục.",
      "- Thêm 1 đến 2 câu tìm mẫu vào `data/search_tests.json` (`top_case`, `top_command` hoặc `top_guide`) để build cảnh báo nếu sau này bài bị tụt khỏi kết quả.",
      "- Không ghi khóa, mật khẩu hoặc token thật vào repo.", "",
      "Sau khi sửa, chạy (kiểm thử tìm kiếm cần Node.js):", "",
      "```bash", f"python3 scripts/build.py --repo {args.repo or '<user>/<repo>'}", "```", "",
      "Lệnh trên sinh lại README này, `docs/proxmox`, `docs/ceph`, `docs/cases`, `docs/runbooks`, `docs/scripts`, `docs/index.html` và `prototype/index.html`. "
      "Thư mục `docs/guides/` là bài viết tay, build chỉ đọc, không ghi đè.", ""]
(ROOT / "README.md").write_text("\n".join(r), encoding="utf-8")

# ---- mindmap HTML ----
for c in cases:
    c.pop("_markdown", None)
    c.pop("_attachments", None)
tpl = (ROOT / "scripts/template.html").read_text(encoding="utf-8")
search_js = (ROOT / "scripts/search.js").read_text(encoding="utf-8")
risk_js = (ROOT / "scripts/risk.js").read_text(encoding="utf-8")
v6_styles = []
for prototype in sorted((ROOT / "prototype/ui-v6").glob("*.html")):
    source = prototype.read_text(encoding="utf-8")
    for style in re.findall(r"<style>(.*?)</style>", source, flags=re.S):
        v6_styles.append(style)
# Gộp CSS mẫu, bỏ dòng trùng (các file mẫu dùng chung một bộ CSS), giữ thứ tự xuất hiện đầu tiên.
_seen, _lines = set(), []
for _style in v6_styles:
    for _line in _style.splitlines():
        if _line.strip() and _line in _seen:
            continue
        _seen.add(_line)
        _lines.append(_line)
merged_v6_css = "/* --- merged prototype/ui-v6 CSS --- */\n" + "\n".join(_lines)
_extra = re.search(r"<style>(.*?)</style>", tpl, flags=re.S)
if _extra:
    merged_v6_css += "\n/* --- site extras (responsive, trang Lệnh) --- */\n" + _extra.group(1)

# Ngày cập nhật: commit mới nhất chạm tới từng file .md (không có git thì dùng ngày build).
import datetime
_today = datetime.date.today().isoformat()
file_dates, _head = {}, _today
try:
    _log = subprocess.run(["git", "log", "--format=@@%cs", "--name-only", "--", "docs/cases", "docs/runbooks", "docs/guides"],
                          cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True).stdout
    _cur = _today
    for _l in _log.splitlines():
        if _l.startswith("@@"):
            _cur = _l[2:]
        elif _l.strip():
            file_dates.setdefault(_l.strip(), _cur)
    _head = subprocess.run(["git", "log", "-1", "--format=%cs"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8").stdout.strip() or _today
except Exception:
    pass
dates = {}
for c in cases:
    f = f"docs/runbooks/{c['id']}.md" if c.get("kind") == "runbook" else f"docs/cases/{c['scope']}/{c['id']}.md"
    dates[c["id"]] = file_dates.get(f, _head)
for g in guides:
    dates[g["id"]] = g.get("updated") or file_dates.get(g["file"], _head)
build_date = max([_head, *dates.values()])
html = (tpl.replace("/*__SEARCH_JS__*/", search_js)
           .replace("/*__RISK_JS__*/", risk_js)
           .replace("/*__SYNONYMS__*/[]", json.dumps(synonyms, ensure_ascii=False))
           .replace("/*__DATA__*/null", json.dumps(data, ensure_ascii=False))
           .replace("/*__COMMAND_RISK__*/{}", json.dumps(command_risk, ensure_ascii=False).replace("</", "<\\/"))
           .replace("/*__LEARN__*/{modules:[]}", json.dumps(learn, ensure_ascii=False).replace("</", "<\\/"))
           .replace("/*__RUNBOOK_META__*/{}", json.dumps(runbook_meta, ensure_ascii=False).replace("</", "<\\/"))
           .replace("/*__HEALTH_CODES__*/{}", json.dumps(health_codes, ensure_ascii=False).replace("</", "<\\/"))
           .replace("/*__REPO__*/", args.repo)
           .replace("/*__DATES__*/{}", json.dumps(dates))
           .replace("/*__BUILD_DATE__*/", build_date)
           .replace("/*__SLUGS__*/{}", json.dumps(slugs))
           .replace("/*__CASES__*/[]", json.dumps(cases, ensure_ascii=False).replace("</", "<\\/"))
           .replace("/*__CASE_META__*/{}", json.dumps(case_meta, ensure_ascii=False).replace("</", "<\\/"))
           .replace("/*__TRIAGE__*/[]", json.dumps(triage, ensure_ascii=False).replace("</", "<\\/"))
           .replace("/*__SCRIPTS__*/[]", json.dumps(scr_list, ensure_ascii=False).replace("</", "<\\/"))
           .replace("/*__TOPICS__*/{}", json.dumps(topics, ensure_ascii=False))
           .replace("/*__LABELS__*/{}", json.dumps(labels, ensure_ascii=False))
           .replace("/*__GUIDES__*/[]", json.dumps(guides, ensure_ascii=False).replace("</", "<\\/")))
style_match = re.search(r"<style>.*?</style>", html, flags=re.S)
if style_match:
    html = html[:style_match.start()] + "<style>/*__V6_CSS__*/</style>" + html[style_match.end():]
html = html.replace("/*__V6_CSS__*/", merged_v6_css)
(ROOT / "docs/index.html").write_text(html, encoding="utf-8")
prototype_tpl = (ROOT / "prototype/template.html").read_text(encoding="utf-8")
prototype_html = (prototype_tpl
                  .replace("/*__TRIAGE__*/[]", json.dumps(triage, ensure_ascii=False).replace("</", "<\\/"))
                  .replace("/*__CASES__*/[]", json.dumps(cases, ensure_ascii=False).replace("</", "<\\/")))
(ROOT / "prototype/index.html").write_text(prototype_html, encoding="utf-8")
nrb = sum(c.get("kind") == "runbook" for c in cases)
nce = sum(c["scope"] == "ceph" and c.get("kind") != "runbook" for c in cases)
npv = sum(c["scope"] == "pve" and c.get("kind") != "runbook" for c in cases)
print(
    f"ok: {len(slugs)} file .md, {nce + npv} case ({nce} Ceph, {npv} Proxmox), "
    f"{nrb} runbook, {len(scr_list)} script, {len(guides)} bài viết, {total} lệnh, Việt hóa {covered}/{total}, "
    f"{linked}/{total_case_cmds} lệnh trong case liên kết được với thư viện"
    .encode("utf-8", errors="replace").decode("utf-8")
)

# ---- kiểm thử tìm kiếm (cần Node.js; dùng đúng scripts/search.js đã nhúng vào web) ----
node = shutil.which("node")
if node:
    rc = subprocess.run([node, str(ROOT / "scripts/check_search.js")]).returncode
    if rc:
        print("CẢNH BÁO: có câu tìm mẫu trong data/search_tests.json không đạt, xem chi tiết ở trên.")
else:
    print("Bỏ qua kiểm thử tìm kiếm: không thấy Node.js (node).")
