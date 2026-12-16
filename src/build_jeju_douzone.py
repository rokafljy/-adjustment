#!/usr/bin/env python3
"""제주은행·더존비즈온 발표 순서 추첨기 빌드.

사용법: python3 src/build_jeju_douzone.py <팀데이터> [출력.html] [순서.json]
  <팀데이터>: teams JSON 파일, 또는 팀 데이터(사진 포함)가 들어 있는 기존 추첨기 HTML
  [순서.json]: 팀명을 발표 순서대로 적은 JSON 배열 (주면 그 순서로 고정, 없으면 완전 랜덤)
로고·캐릭터 이미지는 src/assets/ 에 두면 함께 들어갑니다 (dz.png, jeju.png, dj.png, mega.png, bear.jpg — 없으면 글자로 표시).
팀원 사진·이름과 기업 로고 이미지는 저장소에 올리지 않습니다(.gitignore).
"""
import base64, json, re, struct, sys
from pathlib import Path

src = Path(sys.argv[1]).read_text(encoding="utf-8")
out = Path(sys.argv[2] if len(sys.argv) > 2 else "jeju-douzone.html")
if src.lstrip().startswith("["):
    teams = json.loads(src)
else:  # 기존 HTML 안의 teams=[{...}] 한 줄에서 추출
    line = max(src.splitlines(), key=len)
    teams = json.loads(re.search(r"(\[\{.*\}\])", line).group(1))
teams = [{"co": t.get("co", ""), "name": t["name"],
          "members": [{"n": m.get("n", ""), "p": m.get("p", "")} for m in t.get("members", [])]} for t in teams]
data = json.dumps(teams, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
tpl = (Path(__file__).parent / "jeju-douzone.template.html").read_text(encoding="utf-8")
html, n = re.subn(r"/\*__TEAMS_START__\*/.*?/\*__TEAMS_END__\*/", lambda _: data, tpl, flags=re.S)
assert n == 1, "템플릿에서 팀 데이터 자리를 찾지 못했습니다"


def size(b):  # PNG / JPEG 크기 읽기
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", b[16:24])
    i = 2
    while i < len(b):
        marker, length = b[i + 1], struct.unpack(">H", b[i + 2:i + 4])[0]
        if 0xC0 <= marker <= 0xC3:
            h, w = struct.unpack(">HH", b[i + 5:i + 9])
            return w, h
        i += 2 + length
    raise ValueError("이미지 크기를 읽지 못했습니다")


assets = {}
for f in sorted((Path(__file__).parent / "assets").glob("*.*")):
    if f.suffix.lower() in (".png", ".jpg", ".jpeg"):
        b = f.read_bytes()
        w, h = size(b)
        mime = "image/png" if f.suffix.lower() == ".png" else "image/jpeg"
        assets[f.stem] = {"u": f"data:{mime};base64,{base64.b64encode(b).decode()}", "w": w, "h": h}
html, n = re.subn(r"/\*__ASSETS_START__\*/.*?/\*__ASSETS_END__\*/", lambda _: json.dumps(assets), html, flags=re.S)
assert n == 1, "템플릿에서 이미지 자리를 찾지 못했습니다"
order = json.loads(Path(sys.argv[3]).read_text(encoding="utf-8")) if len(sys.argv) > 3 else []
names = [t["name"] for t in teams]
assert all(n in names for n in order) and len(set(order)) == len(order), "순서 파일의 팀명을 확인하세요"
html, n = re.subn(r"/\*__ORDER_START__\*/.*?/\*__ORDER_END__\*/", lambda _: json.dumps(order, ensure_ascii=False), html, flags=re.S)
assert n == 1, "템플릿에서 순서 자리를 찾지 못했습니다"
out.write_text(html, encoding="utf-8")
print(f"{out}: {len(teams)}팀, 팀원 {sum(len(t['members']) for t in teams)}명, 이미지 {len(assets)}개, {out.stat().st_size/1024:.0f} KB")
