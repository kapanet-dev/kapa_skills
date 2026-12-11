# 플러그인 패키징 구획

이 폴더는 Claude Code·Codex 플러그인 카탈로그의 **승인 원본**이다. 정본 스킬 컬렉션(`00-kapa-start`, `appraisal-practice-standards/`, `laws/`, `rules/`)과 섞지 않는다. 정본 스킬 그래프·관계 등록부·문서 사이트에는 들어가지 않으며, 대신 `tools/plugin_catalogs.py --check`가 따로 검사한다(`tools/validate.py`가 호출).

| 원본(사람이 고침) | 생성물(직접 고치지 않음) |
|---|---|
| `catalog.json` — 마켓 이름·소유자, 플러그인 판(`release.version`), 호스트별 행, 런타임 고정(`runtime`) | `.claude-plugin/marketplace.json`, `.agents/plugins/marketplace.json` |
| `skills/kapa-reader/SKILL.md` — 두 패키지가 같은 바이트로 싣는 스킬 | `plugins/kapa/skills/…`, `plugins/kapa-skills/skills/…` |
| `bootstrap/entry.py` — Claude MCP 부트스트랩(표준 라이브러리, 네트워크 없음) | `plugins/kapa/{.claude-plugin/plugin.json,.mcp.json,entry.py,runtime.json}`, `plugins/kapa-skills/.codex-plugin/plugin.json` |
| | `packages.lock.json` — 패키지별 파일 SHA-256, 판, 패키지 digest |

## 검사

- 생성물은 원본에서 다시 만든 바이트와 같아야 한다. 생성 목록에 없는 파일이 `plugins/`나 두 카탈로그 폴더에 있으면 실패한다.
- 패키지 스킬은 정본 스킬과 같은 검사(`check_skill`: frontmatter·이름·설명 길이·TODO·leaf rule, 갱신 절차 용어 금지)를 받는다. 이름은 정본 스킬과 겹치면 안 된다. 링크는 설치 사본에서도 열리도록 절대 주소만 쓰고, 이 저장소 링크는 `plugin-v<release.version>` 태그에 고정한다.
- Codex 패키지에는 MCP 설정이 없다. Claude 패키지의 `.mcp.json`은 서버 `kapa` 하나, 인수 `["-I","-B","${CLAUDE_PLUGIN_ROOT}/entry.py"]`, 명령은 사용자가 설치 때 넘긴 절대 Python(`${user_config.python}`)이다.
- PR에서는 `--base <기준 커밋>`으로 패키지 digest가 바뀌었는데 판이 그대로이거나 판이 내려가면 실패한다.

## 결속과 자기 SHA 순환 회피

- 패키지 digest = `SHA-256(encode({"files": {경로: sha256}, "name": …, "version": …}))`, encode는 키 정렬·ASCII·공백 없는 JSON이다. U4 실호스트 시험은 불변 후보 checkout과 **호스트가 설치한 사본**에서 이 값을 다시 계산해 대조한다.
- 카탈로그는 상대 경로(`./plugins/…`)만 쓰고 어떤 파일도 자기 커밋 SHA를 담지 않는다. 사용자는 마켓을 태그·커밋으로 고정한다.
- `runtime`은 kapa_mcp 후보의 release identity(저장소·태그·커밋)와 시험 전 `payload.v2.json` SHA-256이다. 그 payload는 skills **콘텐츠** 커밋을 가리키며, 이 패키징 커밋과는 역할이 다르다. 아직 승인된 런타임이 없으므로 `null`이고 플러그인 MCP는 `setup_required`만 반환한다.

## 호스트 형식 확인 (2026-12-11, Windows x86-64)

Claude Code 2.1.341과 Codex 0.175.0을 임시 HOME에서 실제로 실행해 확인했다. `claude plugin validate --strict`가 두 카탈로그 폴더와 두 패키지를 통과시키고, 디렉터리 마켓 등록 → 설치 → `claude mcp list`에서 `plugin:kapa:kapa` 하나가 연결되며 `${CLAUDE_PLUGIN_ROOT}`·`${user_config.python}`이 실제 argv로 치환되는 것을 봤다. 프로젝트 폴더에서 시작해도 부트스트랩의 cwd는 플러그인 데이터 폴더다. Codex는 `.agents/plugins/marketplace.json`을 `.claude-plugin/` 카탈로그보다 우선 읽고, 판 번호는 `.codex-plugin/plugin.json`에서만 읽었다(루트 `plugin.json`만 두면 판이 `local`로 기록됨). `codex debug prompt-input`에 `kapa:kapa-reader`가 나타나고 `codex mcp list --json`은 빈 목록이었다. 두 호스트 모두 A→B→A 재설치가 됐다(Claude는 같은 이름 재등록으로 출처가 바뀌고 `plugin update`가 낮은 판으로도 옮김, Codex는 `marketplace remove` 후 다시 추가). GitHub 출처 마켓은 사정이 다르다: `marketplace add`가 사용자 설정의 `extraKnownMarketplaces`에 선언을 남기고, 선언과 다른 ref로 다시 추가하면 거부(`declared`)되며 `claude plugin marketplace update`도 선언을 옮기지 않는다. `marketplace remove`는 플러그인과 그 설정·데이터를 함께 지운다. 그래서 사용자 갱신 안내(루트 README)와 U4(`kapa_mcp` `tools/u4_host.py`의 `declare`)는 선언의 `ref`만 바꾼 뒤 같은 출처로 다시 추가하고 `claude plugin update`를 실행한다. 2026-12-11 임시 HOME에서 0.2.1(커밋 고정) → `plugin-v0.2.2` 갱신과 그 역방향, 태그 없는 선언의 고정 전환을 확인했다. 그 밖의 OS·판은 U4를 통과하기 전까지 지원으로 표시하지 않는다.
