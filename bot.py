import os
import glob
import json
import random
import requests

INSTANCE_URL = "https://pokeski.fd-sns.com/"
API_TOKEN = os.environ.get("MISSKEY_TOKEN")

def post_request(endpoint, payload):
    url = f"{INSTANCE_URL}/api/{endpoint}"
    headers = {
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    res = requests.post(url, json=payload, headers=headers, timeout=30)
    if not res.ok:
        print(f"Error {res.status_code} on {url}: {res.text}")
        res.raise_for_status()
    return res.json()

def load_all_builds():
    all_builds = []
    files = sorted(glob.glob("builds_*.json"))
    if not files:
        raise FileNotFoundError("builds_*.json ファイルが1つも見つかりません。")
    for file_path in files:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            all_builds.extend(data)
            print(f"読み込み完了: {file_path} ({len(data)}件)")
    return all_builds

def format_note(build):
    moves_text = "\n".join([f"{i+1}. {m}" for i, m in enumerate(build["moves"])])
    return (
        f"【ポケチャン育成論】{build['name']}（{build['category']}）\n\n"
        f"■ 役割・採用理由\n{build['role']}\n\n"
        f"■ 育成データ\n"
        f"・性格（能力補正）：{build['nature']}\n"
        f"・特性：{build['ability']}\n"
        f"・持ち物：{build['item']}\n"
        f"・能力ポイント：{build['points']}\n\n"
        f"■ 技構成\n{moves_text}\n\n"
        f"■ 立ち回りメモ\n{build['memo']}\n"
        f"#ポケモンチャンピオンズ #ポケチャン"
    )

def main():
    if not API_TOKEN:
        raise ValueError("MISSKEY_TOKEN が設定されていません。")

    builds = load_all_builds()
    selected = random.choice(builds)
    note_text = format_note(selected)

    post_request("notes/create", {
        "i": API_TOKEN,
        "visibility": "public",
        "text": note_text
    })
    print(f"投稿完了: {selected['name']} (全{len(builds)}匹中)")

if __name__ == "__main__":
    main()
