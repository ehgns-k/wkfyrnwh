# 앱이 읽는 파일을 쓴다.
#   web/data.js   window.DATA = {...}  (형식: docs/data-schema.md)
#   app.json      실행 파일 설정 (창 제목, 기록 폴더 이름)
import json

META_KEYS = {"title", "window", "storageKey", "dataFolder"}


def write(app_dir, data, meta):
    missing = META_KEYS - set(meta)
    assert not missing, "meta 항목 없음: %s" % ", ".join(sorted(missing))
    web = app_dir / "web"
    web.mkdir(exist_ok=True)
    data = dict(meta=meta, **data)
    (web / "data.js").write_text("window.DATA = " + json.dumps(data, ensure_ascii=False) + ";\n", encoding="utf-8")
    cfg = {"title": meta["window"], "dataFolder": meta["dataFolder"]}
    (app_dir / "app.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def summary(data):
    print("items", len(data["items"]), "judge", len(data["judge"]))
    for c in data["chapters"]:
        print(c["id"], c["title"], len(c["items"]))
