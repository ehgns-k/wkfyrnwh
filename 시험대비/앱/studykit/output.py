# 앱이 읽는 파일을 쓴다.
#   web/data.js   window.DATA = {...}  (형식: docs/data-schema.md)
#   web/img/      원고의 그림 (원고에서 img/파일 로 참조)
#   app.json      실행 파일 설정 (창 제목, 기록 폴더 이름)
import json, re, shutil

META_KEYS = {"title", "sub", "window", "unit", "storageKey", "dataFolder", "examLabel"}


def checklist(md, H, heading="## 만점 체크리스트"):
    """'### 묶음' 아래 '- [ ] 항목' 목록을 킬러 노트로 읽는다."""
    chk = md[md.index(heading):]
    out = []
    for grp in re.split(r"(?m)^### ", chk)[1:]:
        title, body = grp.split("\n", 1)
        out.append({"title": title.strip(), "items": [H(m) for m in re.findall(r"(?m)^- \[ \] (.*)$", body)]})
    return out


def write(app_dir, data, meta, img_dir=None):
    missing = META_KEYS - set(meta)
    assert not missing, "meta 항목 없음: %s" % ", ".join(sorted(missing))
    web = app_dir / "web"
    web.mkdir(exist_ok=True)
    data = dict(meta=meta, **data)
    (web / "data.js").write_text("window.DATA = " + json.dumps(data, ensure_ascii=False) + ";\n", encoding="utf-8")
    if img_dir:
        if (web / "img").exists(): shutil.rmtree(web / "img")
        shutil.copytree(img_dir, web / "img")
    cfg = {"title": meta["window"], "dataFolder": meta["dataFolder"]}
    (app_dir / "app.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def summary(data):
    ch = data["chapters"]
    print("chapters", len(ch), "questions", len(data["questions"]), "cards", len(data["cards"]),
          "steps", sum(len(c["lesson"]) for c in ch))
    for c in ch:
        print(c["id"], c["title"], len(c["lesson"]), "steps", len(c["blanks"]), "blank sets",
              len(c["practice"]), "q", len(c["cards"]), "cards", c["minutes"], "min")
