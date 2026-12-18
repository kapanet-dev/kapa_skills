<!-- SPDX-License-Identifier: AGPL-3.0-only -->

# 정적 사이트

사이트: <https://kapanet-dev.github.io/kapa_skills/>

원본 Markdown은 기존 위치에만 보관한다. `tools/build_site.py`는 Git 추적 Markdown과
출처 이미지를 `.site-src/`에 준비한다. 메타데이터 검증에는 `requirements-docs.txt`에
고정된 MkDocs와 PyYAML을 사용하고, 빌드와 미리보기에는 Zensical을 사용한다.
추적하지 않은 파일은 게시하지 않는다. 비 Markdown 자료·코드 링크는 GitHub의 원본으로
연결한다. 자격 증명이나 저장소 밖의 파일을 읽지 않는다.

## 로컬 빌드

### 도구 준비

Windows PowerShell (설치했다면 새 터미널을 여세요):

```powershell
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { winget install --exact --id Git.Git --source winget --accept-package-agreements --accept-source-agreements }
if (-not (Get-Command uv -ErrorAction SilentlyContinue)) { winget install --exact --id astral-sh.uv --source winget --accept-package-agreements --accept-source-agreements }
```

macOS (Homebrew가 없으면 [공식 설치 안내](https://brew.sh/)를 먼저 따르세요):

```bash
brew install git uv
```

Ubuntu·Debian (sudo가 물으면 로그인 암호 입력):

```bash
sudo apt-get update && sudo apt-get install -y git curl
if ! command -v uv >/dev/null; then (set -e; d=$(mktemp -d); curl -fsSL https://astral.sh/uv/install.sh -o "$d/install.sh"; sh "$d/install.sh"); fi
export PATH="$HOME/.local/bin:$PATH"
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

### 사이트 만들기

uv가 Python 3.12를 준비합니다. 전역 환경은 바꾸지 않습니다. 이미 만든 전용 가상환경은 재사용합니다.

Windows PowerShell:

```powershell
if (-not (Test-Path .venv-docs/Scripts/python.exe)) { uv venv --python 3.12 .venv-docs }
uv pip install --python .venv-docs/Scripts/python.exe --require-hashes -r requirements-docs.txt
```

macOS·Linux (bash/zsh):

```bash
test -x .venv-docs/bin/python || uv venv --python 3.12 .venv-docs
uv pip install --python .venv-docs/bin/python --require-hashes -r requirements-docs.txt
```

### 빌드만 실행하기

엄격 빌드가 성공하면 `site/index.html`이 표시됩니다.

Windows PowerShell:

```powershell
./.venv-docs/Scripts/python.exe -I -B tools/build_site.py --strict
if ($LASTEXITCODE -ne 0) { throw "Staging failed" }
./.venv-docs/Scripts/python.exe -m tools.zensical_pilot build
if ($LASTEXITCODE -ne 0) { throw "Build failed" }
Get-Item site/index.html
```

macOS·Linux (bash/zsh):

```bash
.venv-docs/bin/python -I -B tools/build_site.py --strict && .venv-docs/bin/python -m tools.zensical_pilot build && ls site/index.html
```

### Zensical 미리보기

환경 준비 후 아래 명령 하나로 원고 준비, 엄격 빌드, 편집 링크 보정과 페이지 검증을 실행합니다. 모두 성공하면 로컬 서버가 시작됩니다. 원고 수정 후에는 종료하고 같은 명령을 다시 실행하세요.

미리보기는 http://127.0.0.1:8000/ 에서 확인하고 Ctrl+C로 종료합니다.

Windows PowerShell:

```powershell
./.venv-docs/Scripts/python.exe -m tools.zensical_pilot preview
```

macOS·Linux (bash/zsh):

```bash
.venv-docs/bin/python -m tools.zensical_pilot preview
```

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

`.site-src/`, `site/`, `.venv-docs/`는 gitignore 대상이다. `.site-src/`는 매번
교체되므로 직접 수정하지 않는다. 원문 생성기·색인은 먼저 기존 절차로 갱신한다.
빌드 스크립트는 원문·스킬·그래프·법령 색인을 변경하지 않는다.

- 홈: README와 00-kapa-start의 안내·입구로 연결
- 스킬 색인: 경로의 분류별로 모든 SKILL.md를 그룹화
- 법령 색인: `docs/law-index.json`의 수록 판본·시행일·조문·실무기준
- 관련 스킬: `docs/graph.json`의 들어오는/나가는 인용을 함께 표시
- 디렉터리 링크: README가 있으면 overview로, 없으면 생성한 디렉터리 색인으로 연결
- README는 staging에서만 overview.md로 이름을 바꿔 MkDocs의 index.md 충돌을 피한다.
- 로컬 링크 대상의 존재를 검사하고 `--strict`에서는 누락·저장소 탈출을 실패 처리한다.
  코드 예제는 제외한다. 외부 URL의 응답·법적 유효성이나 모든 원문 앵커까지 검증하는 도구는 아니다.
- Zensical 검색 색인을 사용한다. 검색 순위와 빌드 성능 개선은 후속 작업이다.
- 모든 콘텐츠 페이지의 공지 바는 README의 면책 문구와 law.go.kr·NOTICE 링크를 표시한다.
  생성 색인에는 편집 링크를 숨기고, README 별칭은 원본 README를 편집하도록 연결한다.

## 배포

CI의 기존 필수 `offline-checks`는 그대로 유지하며 별도 `docs-build` 작업이 PR에서도
엄격 빌드만 수행한다. `pages.yml`은 main 푸시/수동 실행에서 빌드 후 GitHub Pages
아티팩트를 배포한다. 공식 액션 SHA는 `git ls-remote --tags`로 확인했다.
Pages 및 OIDC 쓰기 권한은 deploy 작업에만 있다. 저장소 Settings → Pages에서
Source를 **GitHub Actions**로 설정해야 한다. 워크플로 파일만 커밋한 상태에서는
사이트가 게시되지 않으며 main 반영 후 실행되어야 한다.

의존성은 전이 의존성까지 버전과 PyPI SHA-256으로 고정한다. 업데이트 시 별도
가상환경에서 다시 해시를 확인하고 Python 3.12 CI와 엄격 전체 빌드를 수행한다.
