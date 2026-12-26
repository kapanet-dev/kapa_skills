# KAPANET-DEV 감정평가 스킬 (kapa_skills)

> **비공식 프로젝트입니다.** 한국산업인력공단(Q-Net), 국토교통부, 한국감정평가사협회와 무관하며, 이들 기관의 승인·후원을 받지 않았습니다. 공식 정답·법령 해석·감정평가 결과를 보증하지 않으니 중요한 판단은 원문과 공식 자료로 확인하세요.
>
> *Unofficial project — not affiliated with or endorsed by HRDK (Q-Net), the Ministry of Land, Infrastructure and Transport (MOLIT), or the Korea Association of Property Appraisers.*

[스킬·법령·실무기준 사이트](https://kapanet-dev.github.io/kapa_skills/) · [로컬 사이트 빌드](docs/SITE.md) · [KAPANET-DEV 허브(역할별 시작·공지)](https://kapanet-dev.github.io/)

**법령·실무기준을 읽고 업무 순서를 정할 때**는 [실무자 시작 안내](docs/PRACTITIONER.md)를 따른다. 검색·원문 조회를 연결할 때는 [kapa_mcp 안내](https://kapanet-dev.github.io/kapa_mcp/)에서 설치·문제 해결과 도구별 입력·결과를 확인한다. 선택 거래 조회(`kapa-data`)는 [kapa_runtime](https://github.com/kapanet-dev/kapa_runtime#로컬-데이터-조회-mcp), 범용 에이전트 도구 준비는 [agent-kit](https://github.com/kapanet-dev/agent-kit)에서 확인한다.

[![visitors](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/kapanet-dev/kapa_skills/traffic/.traffic/badge-views.json)](https://github.com/kapanet-dev/kapa_skills)
[![clones](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/kapanet-dev/kapa_skills/traffic/.traffic/badge-clones.json)](https://github.com/kapanet-dev/kapa_skills)

감정평가 업무용 에이전트 스킬 저장소. 저장소 입구는 [00-kapa-start](00-kapa-start/SKILL.md) 이다. 두 갈래가 있다.

| 컬렉션 | 내용 | 입구 |
|---|---|---|
| [appraisal-practice-standards](appraisal-practice-standards/README.md) | 「감정평가 실무기준」(국토교통부고시 제2023-522호) [100]–[900] 전 조항. 입구 1 + 작업 절차 4 + 내용 스킬 41 | [00-practice-standards-start](appraisal-practice-standards/00-practice-standards-start/SKILL.md) |
| [laws](laws/README.md) | 관계법령. A층은 주요 법령의 전 조문, B층은 실무기준과 토지보상법 시행규칙 제5장이 조문 번호로 인용한 다른 법령의 조항과 별표, C층은 토지보상법 별표에 열거된 공익사업 근거법 중 A층에 없는 법률에서 토지보상법을 언급한 조문을 수록한다. [수용·보상 절차 안내](laws/workflow-compensation-chain/SKILL.md)는 공익사업 근거법에서 토지보상법과 실무기준으로 이어지는 검토 순서를 설명한다. | [00-laws-start](laws/00-laws-start/SKILL.md) |

## 분류와 색인 관리

- [실무기준 목차](appraisal-practice-standards/README.md)는 `sources/appraisal-practice-standards/`의 고시 순서를 따른다. 제목 전용 구분은 `tools/split_standard.py`의 `TITLE_ONLY`, 본문 배정은 `SKILLS`에서 관리한다.
- [법령명별 색인](laws/by-name.md)은 `sources/laws/manifest.json`의 법령 ID별로 묶는다. 법률·시행령·시행규칙은 별개이며 주제 배정 정본은 `tools/laws/topics/`다. 배정 없음은 이 저장소의 주제 링크가 없다는 뜻이다.
- 이 저장소에서 정본 변경 후 아래 순서로 재생성한다. 생성 표와 MCP용 `docs/law-index.json`은 직접 편집하지 않는다. 다른 저장소의 고정본은 해당 저장소에서 별도로 갱신한다.

```sh
python -I tools/split_standard.py
python -I tools/laws/build_laws.py
python -I tools/laws/build_index.py
python -I tools/split_standard.py --check
python -I tools/laws/build_laws.py --check
python -I tools/laws/build_index.py --check
python -I tools/relations.py --check
python -I tools/validate.py
```

## 내 업무 → 첫 스킬 → 확인할 원문

설치 없이 [GitHub](https://github.com/kapanet-dev/kapa_skills)나 [GitHub Pages](https://kapanet-dev.github.io/kapa_skills/)에서 읽을 수 있다. 아래는 **일반 관행(검증 필요)**에 따른 출발점이다. [실무자 시작 안내](docs/PRACTITIONER.md)에서 원문 확인 경로와 시장자료의 범위를 함께 볼 수 있다.

| 내 업무 | 첫 스킬 | 확인할 원문 |
|---|---|---|
| 감정평가 | [workflow-appraisal](appraisal-practice-standards/workflows/workflow-appraisal/SKILL.md) | [실무기준 원문](appraisal-practice-standards/foundations/foundation-engagement/source.md) [300-3]·[300-4], 해당 물건의 실무기준 |
| 거래사례 정리(현재 비교표는 서울 아파트용) | [거래사례 비교표 안내](docs/PRACTITIONER-COMPARABLES.md) | [구분소유 부동산 실무기준 원문](appraisal-practice-standards/assets/real-estate/asset-condominium/source.md) [610-3.1] |
| 보상평가 | [workflow-compensation-chain](laws/workflow-compensation-chain/SKILL.md) | 사업별 근거법, [토지보상법 제67조·제68조](laws/land-compensation-act/lca-compensation-principles/source.md), 보상 유형별 실무기준 |
| 담보평가 | [overlay-collateral](appraisal-practice-standards/overlays/purpose/overlay-collateral/SKILL.md) | [실무기준 원문](appraisal-practice-standards/overlays/purpose/overlay-collateral/source.md) [710], 의뢰서 |
| 경매평가 | [overlay-auction](appraisal-practice-standards/overlays/purpose/overlay-auction/SKILL.md) | [실무기준 원문](appraisal-practice-standards/overlays/purpose/overlay-auction/source.md) [720], 법원 의뢰서·기록 |
| 평가서 검토 | [workflow-report-review](appraisal-practice-standards/workflows/workflow-report-review/SKILL.md) | [실무기준 원문](appraisal-practice-standards/foundations/foundation-appraisal-report/source.md) [500-3]·[500-4], 목적·물건별 적용 규정 |

## 에이전트가 이 저장소를 쓰는 방법

규칙은 두 갈래로 분리되어 있고 섞지 않는다(`tools/validate.py` 가 검사).
- **읽기 규칙** [skill-reading-rules](rules/skill-reading-rules/SKILL.md): 스킬을 읽고 답하는 모든 작업. 파일을 고치지 않는다.
- **갱신 절차** [skill-update-maintenance](rules/skill-update-maintenance/SKILL.md): 실무기준 또는 관계법령 개정에 따른 스킬 갱신을 명시적으로 지시받았을 때만 쓴다.

1. [저장소 입구](00-kapa-start/SKILL.md)에서 실무기준 업무와 법령 조문 질의를 구분한다. 설치 없이 읽을 때는 [실무기준 입구](appraisal-practice-standards/00-practice-standards-start/SKILL.md) 또는 [관계법령 입구](laws/00-laws-start/SKILL.md)의 안내를 따른다.
   MCP를 연결했다면 서버가 제시한 후보가 의뢰 목적과 물건에 맞는지 확인한다. 예를 들어 기존 평가서의 누락 사항을 찾는 의뢰라면 [평가서 검토](appraisal-practice-standards/workflows/workflow-report-review/SKILL.md)에서 검토 항목을 정한다.
2. 작업 절차 스킬이 가리키는 내용 스킬의 `SKILL.md` 를 읽는다. 요약, 확인사항, 함께 읽을 스킬, 참조 관계가 들어 있다.
3. 판단하거나 인용하기 전에 같은 폴더의 `source.md` 에서 원문을 확인한다. 근거는 실무기준 표기(예: `[610-1.5.2.1-①]`) 또는 조문 표기(예: `토지보상법 시행규칙 제22조`)로 단다.
4. 실무기준이 "감정평가관계법규에 따로 정한 것"으로 넘기는 내용은 `laws/` 의 법령 스킬로 확인한다. 실무기준 스킬의 "참조 관계"에 인용 조문 링크가 있다.

### 도구 준비

Windows PowerShell (설치했다면 새 터미널을 여세요):

```powershell
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { winget install --exact --id Git.Git --source winget --accept-package-agreements --accept-source-agreements }
```

macOS (Homebrew가 없으면 [공식 설치 안내](https://brew.sh/)를 먼저 따르세요):

```bash
brew install git
```

Ubuntu·Debian (sudo가 물으면 로그인 암호 입력):

```bash
sudo apt-get update && sudo apt-get install -y git
```

### 전용 복제본 열기

아래부터 같은 터미널을 사용하세요. 이미 복제했다면 기존 파일을 그대로 사용합니다. 다른 저장소이면 중단하세요.

Windows PowerShell:

```powershell
$repo = Join-Path $env:USERPROFILE 'KAPA-local/kapa_skills'
$url = 'https://github.com/kapanet-dev/kapa_skills.git'
if (-not (Test-Path -LiteralPath $repo)) { git clone --depth 1 $url $repo }
if ((git -C $repo remote get-url origin) -ne $url) { throw 'Unexpected checkout' }
Set-Location -LiteralPath $repo
```

macOS·Linux (bash/zsh):

```bash
repo="$HOME/KAPA-local/kapa_skills"
url='https://github.com/kapanet-dev/kapa_skills.git'
mkdir -p "$HOME/KAPA-local" && { test -d "$repo" || git clone --depth 1 "$url" "$repo"; } && test "$(git -C "$repo" remote get-url origin)" = "$url" && cd "$repo"
```

### 로컬에서 읽기

Windows PowerShell:

```powershell
Get-Content -Encoding utf8 00-kapa-start/SKILL.md -TotalCount 12
```

macOS·Linux (bash/zsh):

```bash
head -n 12 00-kapa-start/SKILL.md
```

입구 이름 `00-kapa-start`이 보이면 준비된 것입니다. 자료 간 상대 링크가 있으므로 개별 파일만 복사하지 마세요. 이 방식은 계정 전체에 스킬을 등록하지 않습니다.

이미 설치하고 로그인한 [Claude Code](https://code.claude.com/docs/en/quickstart) 또는 [Codex CLI](https://developers.openai.com/codex/cli/) 중 하나를 고릅니다. 같은 복제본에서 실행하세요. 첫 실행 시 이 저장소를 신뢰하는 경우에만 신뢰 확인을 선택하세요.

Claude Code:

Windows PowerShell:

```powershell
claude '00-kapa-start/SKILL.md와 rules/skill-reading-rules/SKILL.md를 먼저 읽고, 원문을 찾는 경로 하나를 파일명과 함께 알려줘. 파일을 바꾸지 마.'
```

macOS·Linux (bash/zsh):

```bash
claude '00-kapa-start/SKILL.md와 rules/skill-reading-rules/SKILL.md를 먼저 읽고, 원문을 찾는 경로 하나를 파일명과 함께 알려줘. 파일을 바꾸지 마.'
```

Codex:

Windows PowerShell:

```powershell
codex '00-kapa-start/SKILL.md와 rules/skill-reading-rules/SKILL.md를 먼저 읽고, 원문을 찾는 경로 하나를 파일명과 함께 알려줘. 파일을 바꾸지 마.'
```

macOS·Linux (bash/zsh):

```bash
codex '00-kapa-start/SKILL.md와 rules/skill-reading-rules/SKILL.md를 먼저 읽고, 원문을 찾는 경로 하나를 파일명과 함께 알려줘. 파일을 바꾸지 마.'
```

### 프로젝트 스킬로 설치 (선택)

매번 입구 파일명을 말하지 않으려면 클라이언트를 닫고 같은 복제본에 **입구 하나만** 등록하세요. Claude Code는 `.claude/skills`, Codex는 `.agents/skills`를 탐색합니다. 원본 자료는 옮기지 않습니다. 아래는 두 클라이언트에 동일한 프로젝트 스킬을 등록하며 기존 파일은 덮어쓰지 않습니다.

Windows PowerShell:

```powershell
$body = @'
---
name: kapa-local-reader
description: 감정평가 실무기준과 법령을 이 저장소에서 읽기 전용으로 찾아볼 때 사용합니다.
---
저장소 루트의 00-kapa-start/SKILL.md와 rules/skill-reading-rules/SKILL.md를 먼저 읽고 원문 링크를 따르세요. 파일을 변경하지 마세요.
'@
foreach ($base in '.claude/skills','.agents/skills') {
  $dir = Join-Path $repo "$base/kapa-local-reader"
  [void](New-Item -ItemType Directory -Force $dir)
  $file = Join-Path $dir 'SKILL.md'
  if (-not (Test-Path -LiteralPath $file)) { [IO.File]::WriteAllText($file,$body) }
  Get-Item $file
}
```

macOS·Linux (bash/zsh):

```bash
for base in .claude/skills .agents/skills; do
  dir="$repo/$base/kapa-local-reader"
  mkdir -p "$dir" && if [ ! -e "$dir/SKILL.md" ]; then (set -C; cat > "$dir/SKILL.md" <<'SKILL'
---
name: kapa-local-reader
description: 감정평가 실무기준과 법령을 이 저장소에서 읽기 전용으로 찾아볼 때 사용합니다.
---
저장소 루트의 00-kapa-start/SKILL.md와 rules/skill-reading-rules/SKILL.md를 먼저 읽고 원문 링크를 따르세요. 파일을 변경하지 마세요.
SKILL
  ); fi
  ls "$dir/SKILL.md"
done
```

두 `SKILL.md` 경로가 나오면 복제본에서 클라이언트를 다시 시작하세요. Claude Code에서 `/kapa-local-reader`, Codex에서 `$kapa-local-reader`를 선택합니다. 아래 사용 중지 단계는 이 두 프로젝트 등록도 함께 옮깁니다.

### 사용 중지

도구를 닫고 아래를 실행하면 이 안내 전용 복제본이 `.saved`로 이동합니다. 원고·생성물은 보존합니다. 백업 이름이 이미 있으면 덮어쓰지 않습니다. 완전히 제거하려면 보존할 변경이 없는지 확인한 뒤 파일 관리자에서 이 `.saved` 폴더만 휴지통으로 옮기세요. 공유 도구는 제거하지 않습니다.

Windows PowerShell:

```powershell
Set-Location $env:USERPROFILE
$repo = Join-Path $env:USERPROFILE 'KAPA-local/kapa_skills'
if ((Test-Path -LiteralPath $repo) -and -not (Test-Path -LiteralPath "$repo.saved")) { Move-Item -LiteralPath $repo -Destination "$repo.saved" }
```

macOS·Linux (bash/zsh):

```bash
cd "$HOME" && repo="$HOME/KAPA-local/kapa_skills"
if [ -d "$repo" ] && [ ! -e "$repo.saved" ]; then mv "$repo" "$repo.saved"; fi
```

## 플러그인으로 설치 (Claude Code · Codex)

이 저장소는 두 호스트의 플러그인 카탈로그도 제공한다. 플러그인은 `plugin-v<판>` 태그로 고정해 설치한다. 아래 예시의 `0.2.2`는 현재 발행된 판이며, 새 판은 [릴리스 페이지](https://github.com/kapanet-dev/kapa_skills/releases)에 적힌 시험된 판만 쓴다. 두 카탈로그와 `plugins/` 사본은 [`packaging/`](https://github.com/kapanet-dev/kapa_skills/blob/main/packaging/README.md)의 승인 원본에서 생성된다. 지원 표시는 실제 호스트 시험(U4)을 통과한 OS·호스트 판에만 한다.

- Claude Code (`kapa@kapanet`): `kapa-reader` 스킬 + 로컬 MCP 서버 하나(`plugin:kapa:kapa`). 이 판의 MCP는 준비 상태만 알려 주는 `kapa_setup_status` 도구 하나를 열고 `setup_required`를 반환한다. 시험 자료·원본을 내려받지 않는다. 기존 수동 `kapa` 등록은 그대로 둔다.
- Codex (`kapa@kapanet`): `kapa-reader` 스킬만. MCP 서버를 등록하지 않는다.

### Claude Code 설치

Windows PowerShell (Python 3.12의 **절대 경로**를 플러그인 설정으로 넘긴다. PATH 검색은 쓰지 않는다. Python 3.12가 없으면 먼저 `winget install --exact --id Python.Python.3.12 --source winget`. uv 등으로 설치해 `py -3.12`가 찾지 못하는 Python 3.12라면 `$py = & py -3.12`로 시작하는 줄 전체를 `$py = 'C:\...\python.exe'`(그 Python의 절대 경로)로 바꾼다. `$ErrorActionPreference`·`$ver` 줄은 그대로 둔다. 블록 전체를 한 번에 붙여 넣는다. 확인이 실패하면 뒤 명령은 실행되지 않는다):

```powershell
& {
$ErrorActionPreference = 'Stop'; $ver = '0.2.2'
$py = & py -3.12 -I -c "import sys; print(sys.executable)"; if ($LASTEXITCODE -or -not $py) { throw 'Python 3.12가 필요합니다' }
claude plugin marketplace add "kapanet-dev/kapa_skills#plugin-v$ver"
claude plugin install kapa@kapanet --config "python=$py"
claude plugin list
}
```

macOS/Linux:

```bash
ver=0.2.2
py="$(python3.12 -I -c 'import sys; print(sys.executable)')" && claude plugin marketplace add "kapanet-dev/kapa_skills#plugin-v$ver" && claude plugin install kapa@kapanet --config "python=$py"
claude plugin list
```

`claude plugin list`의 `kapa@kapanet`이 `Version: 0.2.2`, `Status: ✔ enabled`이고, 새 세션에서 `claude mcp list`에 `plugin:kapa:kapa`가 하나만 보이면 된다. 제거는 `claude plugin uninstall kapa@kapanet`이다.

### Claude Code 갱신 (이미 설치한 사용자)

`marketplace add`는 마켓을 사용자 설정(`settings.json`)의 `extraKnownMarketplaces.kapanet`에 **선언**한다. 선언된 GitHub 마켓은 다른 태그로 다시 추가할 수 없고(`Cannot add marketplace "kapanet": its source doesn't match its extraKnownMarketplaces entry`), `claude plugin marketplace remove kapanet`은 설치된 플러그인과 그 설정(`python`)·데이터까지 지우므로 **쓰지 않는다**. 대신 선언의 `ref`만 새 태그로 옮긴 뒤, 같은 출처로 마켓을 다시 추가하고 플러그인을 갱신한다. 설정 파일은 `settings.json.bak`으로 먼저 백업한다. `ref`를 옮긴 뒤 다시 추가하기 전까지는 `kapa@kapanet`이 `failed to load`로 보이는데, 다음 명령이 바로 해결한다. `claude plugin marketplace update kapanet`만으로는 옮겨지지 않는다.

Windows PowerShell (`$ver`에 옮길 판을 넣는다. 블록 전체를 한 번에 붙여 넣는다. 선언을 찾지 못하면 설정을 바꾸지 않고 멈춘다):

```powershell
& {
$ErrorActionPreference = 'Stop'; $ver = '0.2.2'
$f = Join-Path $(if ($env:CLAUDE_CONFIG_DIR) { $env:CLAUDE_CONFIG_DIR } else { "$env:USERPROFILE\.claude" }) 'settings.json'
Copy-Item $f "$f.bak"
$s = [IO.File]::ReadAllText($f) | ConvertFrom-Json
$m = $s.extraKnownMarketplaces.kapanet.source
if ($m.source -ne 'github' -or $m.repo -ne 'kapanet-dev/kapa_skills') { throw 'kapanet 마켓 선언을 찾지 못했습니다' }
$m | Add-Member -Force NoteProperty ref "plugin-v$ver"
[IO.File]::WriteAllText($f, ($s | ConvertTo-Json -Depth 32), (New-Object Text.UTF8Encoding $false))
claude plugin marketplace add "kapanet-dev/kapa_skills#plugin-v$ver"
claude plugin update kapa@kapanet
claude plugin marketplace list
claude plugin list
}
```

macOS/Linux (블록 전체를 한 번에 붙여 넣는다. 어느 단계든 실패하면 멈춘다):

```bash
(
set -eu
ver=0.2.2
f="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/settings.json"
cp "$f" "$f.bak"
python3.12 -I - "$f" "plugin-v$ver" <<'EOF'
import json, sys
f, ref = sys.argv[1:]
with open(f, encoding='utf-8') as h:
    s = json.load(h)
m = s.get('extraKnownMarketplaces', {}).get('kapanet', {}).get('source', {})
if m.get('source') != 'github' or m.get('repo') != 'kapanet-dev/kapa_skills':
    sys.exit('kapanet 마켓 선언을 찾지 못했습니다')
m['ref'] = ref
with open(f, 'w', encoding='utf-8') as h:
    h.write(json.dumps(s, ensure_ascii=False, indent=2) + '\n')
EOF
claude plugin marketplace add "kapanet-dev/kapa_skills#plugin-v$ver"
claude plugin update kapa@kapanet
claude plugin marketplace list
claude plugin list
)
```

확인: `claude plugin update`가 `Plugin "kapa" updated from <이전 판> to 0.2.2`(이미 같은 판이면 최신이라는 안내)를 출력하고, `claude plugin marketplace list`의 `kapanet`이 `Source: GitHub (kapanet-dev/kapa_skills@plugin-v0.2.2)`, `claude plugin list`의 `kapa@kapanet`이 `Version: 0.2.2`, `Status: ✔ enabled`이면 된다. 플러그인 설정(`python`)은 그대로 남는다. 새 세션을 열어야 적용된다. 되돌리기도 같은 절차에 낮은 판을 넣으면 된다. 단, [릴리스 페이지](https://github.com/kapanet-dev/kapa_skills/releases)에 `plugin-v<판>` 태그로 발행된 판만 넣을 수 있다(없는 태그는 `Remote branch plugin-v… not found`로 실패한다). 태그 없이 `kapanet-dev/kapa_skills`로 미리보기판을 설치했던 사용자도 이 절차로 태그에 고정된다.

### Codex

모든 OS:

```bash
codex plugin marketplace add kapanet-dev/kapa_skills --ref plugin-v0.2.2
codex plugin add kapa@kapanet
codex plugin list --json
```

`codex plugin list --json`의 `kapa@kapanet`이 `"version": "0.2.2"`, `"enabled": true`이면 된다. 태그에 고정된 마켓은 `codex plugin marketplace upgrade kapanet`으로 다른 판으로 옮겨지지 않는다. 갱신·되돌리기는 `codex plugin marketplace remove kapanet` → `codex plugin marketplace add kapanet-dev/kapa_skills --ref plugin-v<판>` → `codex plugin add kapa@kapanet` 순서다(Codex에는 위 Claude 선언 제약이 없다). 제거는 `codex plugin remove kapa@kapanet`이다.

## 구조

```text
00-kapa-start/                     저장소 입구
rules/                             규칙: skill-reading-rules(읽기) · skill-update-maintenance(갱신)
laws/                              관계법령 (laws/README.md)
appraisal-practice-standards/
├── 00-practice-standards-start/   입구
├── workflows/                     작업 절차: workflow-appraisal(+facets.md, cases.md) · lookup-clause(+terms.md)
│                                             · workflow-report-review · workflow-engagement-check
├── foundations/  foundation-*     기반: 공통 [100]~[500]
├── assets/       asset-*          기반: 물건 [600] — real-estate · industrial · movables([640] 의제부동산+[670-1] 동산) · intangibles · income-and-loss
└── overlays/     overlay-*        특칙: purpose/ 목적별 [700] · compensation/ 보상평가 [800]
packaging/                         플러그인 승인 원본(카탈로그 행·kapa-reader·부트스트랩). 정본 스킬과 별도 구획
plugins/ · .claude-plugin/ · .agents/plugins/   packaging/에서 생성한 설치 사본·두 카탈로그(직접 수정 금지)
```

- 폴더는 실무기준의 장 순서가 아니라 **에이전트가 규정을 쌓아 쓰는 방식**으로 나눴다.
- 평가 하나는 "기반(foundations + 해당 assets) 위에 특칙(overlays)을 얹은" 우선순위 스택이다.
  보통 특칙은 하나지만, 특칙 원문이 다른 특칙을 부르면 함께 읽는다(workflow-appraisal 2단계).
- 이름은 `<층>-<주제>` 이고 폴더 이름과 같으며, 저장소 안에서 유일하다.
- 설계 검토(진입 방식 비교, 폴더 구조 근거, 독립 에이전트 검토 결과)는 [docs/ROUTING.md](docs/ROUTING.md) 에 있다.

설계는 [@skills: Attention is all you have (arXiv:2608.12610)](https://arxiv.org/abs/2608.12610)를 따른다.
- 스킬을 설치해 설명을 프롬프트에 상주시키지 않고, 경로로 주소를 붙여 필요할 때 읽는다.
- 디렉터리는 메뉴다. 예: `…/assets/real-estate` 를 읽으면 부동산 스킬 목록이 나온다.
- leaf rule 을 지킨다(스킬 안에 스킬 없음).
- description 은 사실만 담은 한 줄로 쓴다.
- 상주시킨다면 입구 한 줄만 둔다: `.atskills/.autotrigger` 에 `gh:kapanet-dev/kapa_skills/00-kapa-start`. 실무기준과 관계법령 양쪽으로 갈라진다(실무기준만 쓰면 `…/appraisal-practice-standards/00-practice-standards-start`).

@skills 클라이언트가 없는 에이전트는 파일을 직접 읽으면 된다.
스킬을 설치하는 도구(Claude Code·Codex 등)라면 스킬 폴더를 복사해도 된다. 이름이 유일하므로 충돌하지 않는다.

## 원문과 재생성

관계법령(`laws/`)의 수집·생성·검증·갱신 도구는 [laws/README.md](laws/README.md) 의 "도구" 표에 있다. 아래는 실무기준 도구다.

- `tools/fetch_standard.py`: 국가법령정보센터 행정규칙 본문(AJAX 엔드포인트)을 받아 `sources/appraisal-practice-standards/<admRulSeq>.txt` 로 저장한다.
  본문 속 산식 이미지 3개는 `img-<flSeq>.gif` 로 저장한다.
- `tools/split_standard.py`:
  - 원문을 조항 단위로 파싱하고 배정표(`SKILLS`)대로 각 스킬 폴더에 `source.md` 를 쓴다.
  - `SKILL.md` 의 자동 생성 블록(근거, 조항 목차, 참조 관계)만 갱신한다.
  - `--check` 는 모든 조항이 정확히 한 스킬에 배정됐는지 확인한다.
- `tools/validate.py`:
  - frontmatter, 이름 유일성, leaf rule, 깨진 링크를 검사한다.
  - 입구·workflows 가 모든 스킬을 다루는지 검사한다.
  - `split_standard.py --check`·`build_laws.py --check`·`build_index.py --check`·`graph.py --check`·`relations.py --check` 를 함께 실행한다.
  - 읽기 규칙과 갱신 절차의 분리(`rules/`)를 검사한다.
- [스킬 관계 등록부](docs/RELATIONS.md): 기존 인용 그래프를 유지하면서 탐색 후보, 수록 범위, 확인한 규칙 관계를 별도 조회 뷰에 모은다. 가드의 충족이나 법적 적용 여부를 보증하지 않는다.

```sh
python -I tools/fetch_standard.py --check  # 현행 고시가 저장소 판본과 같은지 확인
python -I tools/fetch_standard.py          # 원문 다시 받기 (개정 시 새 admRulSeq 인자)
python -I tools/split_standard.py          # source.md·생성 블록 갱신
python -I tools/validate.py                # 검증 (오류 0 이어야 함)
```

실무기준이나 관계법령이 개정되면 [rules/skill-update-maintenance](rules/skill-update-maintenance/SKILL.md) 절차를 따른다.
- 어느 쪽 개정이든 `fetch_standard.py --check`·`fetch_laws.py --check` 로 둘 다 확인한다.
- 이슈는 `.github/ISSUE_TEMPLATE` 의 "실무기준 개정 반영" 또는 "관계법령 개정 반영" 템플릿으로 연다.

## 공개 정책과 이용 시 주의사항

2026-11-11 정책에 따라 GitHub 저장소는 공개할 수 있다. HF 시장 데이터셋 `kapanet-dev/kapa-market-data`는 공개이며, HF staging 데이터셋은 비공개로 유지한다. 인증정보는 어떤 저장소에도 두지 않는다. 외부 자료의 라이선스와 재배포 제한은 계속 지킨다.

공개는 법적 정확성·최신성 또는 공식답안 지위를 보증하지 않는다. 적용 시점의 원문과 관계법규를 직접 확인한다. 보안 취약점은 [보안 정책](SECURITY.md)에 따라 비공개로 신고한다.

상단 배지는 GitHub 저장소 traffic views와 clone 수를 나타내며 외부 방문 추적 픽셀은 사용하지 않는다. `uniques`는 일별 합계로, 평생 중복 제거한 사용자 수가 아니다. 일일 집계는 [traffic 워크플로](.github/workflows/traffic.yml)가 main을 동기화한 `traffic` 브랜치에 보존한다. 첫 성공 실행 전에는 배지가 없거나 오류로 보일 수 있다. KAPANET-DEV 운영자는 중앙 `kapanet-dev/.github` 공개, 제한된 `TRAFFIC_TOKEN` Actions secret(Administration 읽기 전용), `contents: write` 허용 및 traffic 브랜치의 정상 push 허용을 확인해야 한다. 집계 데이터는 main에서 편집하거나 역병합하지 않는다.

## Codespaces

GitHub의 **Code → Codespaces**에서 작업 공간을 만들면 문서 빌드 의존성이 CI와 같은 해시로 자동 설치된다.
터미널에서 `python -I -B tools/validate.py`와 `python -I -B -m unittest discover -s tools -t . -p "test_*.py"`를 실행한다.
`LAW_OC` 등 외부 API 인증정보는 제공되지 않으며, 위 오프라인 검사에는 필요하지 않다.

## CI

- [GitHub Actions CI](.github/workflows/ci.yml)는 모든 PR, `main` 푸시, 수동 실행에서 Python 3.12로 오프라인 검증을 수행한다.
- 한 작업에서 PR 변경 경로에 따라 실무기준·법령·구조 검증·도구 테스트를 선택한다. `LICENSE` 같은 비 Markdown 링크 대상까지 모든 경로 변경은 구조·링크 검증, `tools/` 변경은 전체 단위 테스트 대상이며, 생성기 사이에 공유하는 원문·색인 입력은 관련 검사를 함께 실행한다. 법령 색인 생성기가 있으면 `build_index.py --check`도 실행한다.
- PR은 이벤트의 기준 SHA와 헤드 SHA가 체크아웃된 병합 커밋의 두 부모와 정확히 일치할 때만 변경 경로를 사용한다. 일치하지 않으면 전체 검사하고 공백은 빈 트리와 비교한다. 일반 푸시는 조상인 `before`를 사용한다. 강제 푸시는 공통 조상을 사용하되 전체 검사한다. 수동 실행·기준 누락·공통 조상 없음·변경 조회 실패도 전체 검사한다. 공백 검사는 같은 기준을 사용하며 기준이 없으면 빈 트리, 수동 실행에 부모가 있으면 `HEAD^`, 부모 없는 HEAD 는 항상 빈 트리와 비교한다. 선택 결과와 이유는 실행 요약에 남긴다.
- 공백 검사는 일반 변경 비교와 빈 트리 비교 모두에서 기계 생성 원문인 `**/source.md`와 `sources/laws/*/annex/*.txt`를 제외한다. 원문 공백은 보존하고 생성물은 생성기 `--check` 단계로 검증한다. 사람이 작성하는 파일(`annex-md/*.md`, `SKILL.md` 포함)은 두 비교 모두 공백 검사 대상이다.
- 현행 고시·법령 조회는 네트워크와 인증이 필요하므로 CI에서 실행하지 않는다. 비밀정보와 정기 실행 없이, 개정 확인은 사용자 요청에 따라 갱신 절차에서 수행한다.

### 토지 비교 파일럿

[토지 사례 유사성 및 평가 적정성 검토표](docs/LAND-CASE-REVIEW.md)에서 후보별 차이와 채택 사유를 기록한다.

[토지 목적별 비교](docs/comparisons/land.md)는 같은 토지에 대한 여러 의뢰를 구별한다.
결정표·검증 fixture의 r12 승인본은 Git에 바이트 그대로 저장된다. 원문은 승인본에 기록된 Git 커밋을 읽으므로, 확인 또는 재생성은 그 커밋이 있는 전체 체크아웃에서 한다.

```sh
python -I -B tools/comparisons.py --check
python -I -B tools/check_land_baseline.py
python -I -B tools/comparison_tests.py
```

비교 문서와 인덱스는 `python -I -B tools/comparisons.py`로 함께 재생성한다. 합성 사례 기대값을 결정 결과에서 다시 만들지 않는다.
CI는 관련 경로가 바뀌거나 판정할 수 없을 때만 비교 검사 단계를 실행하며 기존 필수 job은 계속 보고한다.

### 표준 테스트 탐색과 위협 모델

저장소 루트에서 `python -I -B tools/ci_tests_supervise.py` 를 실행한다.
감독 실행기는 먼저 `python -I -B tools/ci_layout_check.py` 로 구조만 검사한다.
이 검사는 tools 코드를 import하지 않으며, `tools/**/test_*.py` 파일이 없거나
테스트 파일명이 unittest의 파일명 정규식에 맞지 않으면 실패한다.
패키지 폴더명은 Python 3.12·3.14의 표준 탐색처럼 식별자·예약어 여부를 검사하지 않는다
(`class`, `my-pkg`, `123abc`도 허용).
테스트 폴더에서 `tools/` 까지의 각 폴더에는 `__init__.py` 파일이 있어야 한다.

그다음 저장소 루트에서 다음 **표준 명령을 그대로** 별도 프로세스로 실행한다.

```sh
python -I -B -m unittest discover -s tools -t . -p "test_*.py" -v
```

Python 3.12·3.14에서 `-I` 와 함께 사용해도 unittest의 `-t .` 가 저장소 루트를
검색 경로에 추가하므로 tools 패키지를 탐색한다. 별도 로더, import 도달 관찰자,
import 캐시 조작, 완료 표지 없이 표준 unittest의 import·load_tests·skip 동작을 따른다.
테스트는 패키지 import 또는 테스트 파일 자체의 최소한의 형제 경로 설정을 사용한다.
`-B` 는 바이트코드 생성을 막으며 CI는 `PYTHONDONTWRITEBYTECODE=1` 도 설정한다.

stdout·stderr는 그대로 출력하되 판정에 필요한 경계 이전 stderr만 메모리에 보관한다.
성공하려면 종료 코드가 0이고, 외부 테스트 프로세스 종료 직후 이미 버퍼에 있는 stderr를
비차단으로 수집해 경계를 기록한다. 각 수집은 시작 시 대기 중인 바이트 수로 제한하여
계속 출력하는 하위 프로세스도 잠금을 무한히 점유하지 못하며 종료 후 10초 대기를 지킨다.
경계 이전 stderr의 마지막 `Ran N tests` 요약과 그 직후 비어 있지 않은 줄의 `OK` 또는
`OK (...)` 가 모두 있어야 한다. 이후 하위 프로세스 출력은 표시하되 판정에서는 제외한다.
N은 1 이상이어야 하며, 0이면 OK 줄에
`skipped=K` (K ≥ 1)가 있어야 한다. `os._exit(0)` 같은 우발적 조기 종료로 요약이
없거나, 빈 실행·실패 종료·마지막 OK 누락이면 원인을 표시하고 실패한다.

테스트 파일과 패키지 초기화 코드는 PR에서 검토하는 **신뢰된 코드**이며 임의의 코드를
실행할 수 있다. 이 검사는 패키지 구조와 출력 기반 완료 여부만 확인하는 것이지,
파일별 탐색 도달·모든 테스트의 실행을 증명하거나 샌드박스·악성 테스트 방어를 제공하지 않는다.
신뢰된 load_tests나 result.stop()의 동작도 표준 unittest에 맡긴다.
고의적인 출력 위조나 우회는 CI가 아니라 코드 리뷰에서 차단한다.

## 버전과 변경 이력

- 현재 버전과 변경 내용: [CHANGELOG.md](CHANGELOG.md)
- 버전·기록 규칙: [docs/RELEASING.md](docs/RELEASING.md)
  - 실무기준 개정과 관계법령 내용 변경은 MINOR 를 올린다. 법령의 개정 표시만 바뀌면 PATCH 다.
  - CHANGELOG 각 버전에 근거 고시 번호(실무기준)와 법령별 판본 변화(관계법령)를 기록한다.

## Python 전체 검사

저장소 루트의 Python 3.12 가상환경에서 다음 명령을 실행합니다. 기존 CI의 검증 작업도 변경 경로와 관계없이 한 번 실행합니다.

```sh
python -m pip install ruff==0.14.10
python -I -B tools/check_python.py
```

검사기는 Git이 추적하는 모든 `.py`와 `.pyi`를 NUL 구분으로 찾아 작업 트리의 내용을 검사합니다. 새 파일은 먼저 `git add`로 등록하세요. lint와 포맷 검사 모두 `--isolated --target-version py312`를 사용하며 파일을 수정하지 않습니다.

- [부트스트랩 원본과 생성 사본](packaging/README.md)인 `packaging/bootstrap/entry.py`와 `plugins/kapa/entry.py`는 배포 패키지의 바이트를 보존하기 위해 포맷에서만 제외합니다. 두 파일 모두 lint를 실행하고 `packaging/packages.lock.json`의 SHA-256과 대조합니다.
- 법령·실무기준 원문, 생성된 스킬 본문과 색인, 승인된 비교 자료는 Python 파일이 아니므로 대상에 포함되지 않습니다. 생성 도구와 테스트 코드는 포함합니다. 현재 추적 중인 외부 Python 원문은 없습니다.

수기 파일을 수정할 때는 `python -m ruff check --isolated --target-version py312 --fix --no-unsafe-fixes 경로`와 `python -m ruff format --isolated --target-version py312 경로`를 사용한 뒤 전체 검사를 다시 실행합니다.

## 라이선스와 출처

법령 원문은 국가법령정보센터(law.go.kr) 현행 법령이며 「저작권법」 제7조에 따라 보호받지 않는다.

이 저장소는 **[GNU Affero General Public License v3.0 (AGPL-3.0-only)](LICENSE)** 으로 배포한다. AGPL 이 적용되는 범위는 다음과 같다.

- 스킬 묶음의 구성: 분류 체계, 이름, 조항 배정
- 요약
- 입구·작업 절차 스킬
- 문서
- 도구

원문인 「감정평가 실무기준」은 국토교통부 고시(행정규칙)라 「저작권법」 제7조에 따라 보호받지 않으며, 원문 텍스트 자체는 누구나 이용할 수 있다.
자세한 내용은 [NOTICE.md](NOTICE.md) 에 있다. 요약과 라우팅 문서는 보조 자료다. 법적 판단은 원문과 관계법규로 확인한다.
