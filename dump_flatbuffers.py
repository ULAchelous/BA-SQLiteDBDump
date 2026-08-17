#!/usr/bin/env python3

import json
import os
import re
import sqlite3

import MX.Data.Excel.ScenarioScriptExcel as ScenarioScriptExcel

DB_PATH     = r"ExcelDB_decrypted.db"
OUT_DIR     = r"D:\BA_RESOURCE\scenario_json"
TITLE_LANG  = "TextJp"


conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()


rows = cur.execute(
    "SELECT GroupId, Bytes FROM ScenarioScriptDBSchema ORDER BY GroupId"
).fetchall()
conn.close()
print(f"[*] Loaded {len(rows)} rows")


def s(v):
    return v.decode("utf-8") if isinstance(v, bytes) else (v or "")

def parse_blob(gid, blob):
    fb = ScenarioScriptExcel.ScenarioScriptExcel.GetRootAsScenarioScriptExcel(blob, 0)
    return {
        "GroupId":         gid,
        "SelectionGroup":  fb.SelectionGroup(),
        "BGMId":           fb.Bgmid(),
        "Transition":      fb.Transition(),
        "BGName":          s(fb.Bgname()),
        "BGEffect":        s(fb.Bgeffect()),
        "ScriptKr":        s(fb.ScriptKr()),
        "TextJp":          s(fb.TextJp()),
        "TextTh":          s(fb.TextTh()),
        "TextTw":          s(fb.TextTw()),
        "TextEn":          s(fb.TextEn()),
        "VoiceId":         fb.VoiceId(),
        "TeenMode":        fb.TeenMode(),
    }


from collections import OrderedDict
groups = OrderedDict()

for gid, blob in rows:
    if not blob:
        continue
    try:
        rec = parse_blob(gid, blob)
        groups.setdefault(gid, []).append(rec)
    except Exception as e:
        print(f"  [!] GroupId={gid} parse error: {e}")

print(f"[*] Total unique GroupIds: {len(groups)}")


def sanitize_filename(text, max_len=60):
    if not text:
        return "untitled"

    text = re.sub(r'\s+', ' ', text.strip())

    text = re.sub(r'[\\/:*?"<>|]', '_', text)

    return text[:max_len].rstrip()


os.makedirs(OUT_DIR, exist_ok=True)

index_data = []

for gid, records in groups.items():

    first = records[0]
    raw_title = first.get(TITLE_LANG, "")
    title = sanitize_filename(raw_title)

    titles = {}
    for lang in ["ScriptKr", "TextJp", "TextEn", "TextTw", "TextTh"]:
        t = first.get(lang, "")
        if t:
            titles[lang] = t[:80]


    fname = f"scenario_G{gid}_{title}.json"
    fpath = os.path.join(OUT_DIR, fname)

    with open(fpath, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)

    index_data.append({
        "GroupId":      gid,
        "Title":        raw_title[:80],
        "Titles":       titles,
        "RecordCount":  len(records),
        "Branches":     sorted(set(r["SelectionGroup"] for r in records)),
        "File":         fname,
    })


index_path = os.path.join(OUT_DIR, "scenario_index.json")
with open(index_path, "w", encoding="utf-8") as f:
    json.dump(index_data, f, ensure_ascii=False, indent=2)


print(f"\n{'='*60}")
print(f"导出完成")
print(f"   目录: {OUT_DIR}")
print(f"   文件数: {len(groups)} + index")
print(f"   标题语言: {TITLE_LANG}")
print(f"{'='*60}")