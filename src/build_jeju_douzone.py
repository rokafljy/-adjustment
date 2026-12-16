#!/usr/bin/env python3
"""제주은행·더존비즈온 발표 순서 추첨기 빌드.

사용법: python3 src/build_jeju_douzone.py <팀데이터> [출력.html]
  <팀데이터>: teams JSON 파일, 또는 팀 데이터(사진 포함)가 들어 있는 기존 추첨기 HTML
팀원 사진·이름은 개인정보이므로 결과물(jeju-douzone.html)은 저장소에 올리지 않습니다(.gitignore).
"""
import json, re, sys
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
out.write_text(html, encoding="utf-8")
print(f"{out}: {len(teams)}팀, 팀원 {sum(len(t['members']) for t in teams)}명, {out.stat().st_size/1024:.0f} KB")
