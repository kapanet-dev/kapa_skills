# 스킬 관계 등록부

[relations.json](relations.json)은 원문 소유권, 인용, 탐색 경로, 확인된 규칙 관계를 한곳에서 조회하는 생성물이다. 규정의 적용 여부는 관계 유형과 상태만으로 결정하지 않는다. 기존 [인용 그래프](graph.json)와 그 소비자는 그대로 유지한다.

## 관계 유형과 상태

| 유형 | 방향과 출처 | 상태 |
|---|---|---|
| `owned_by` | 현행 법령 조문·실무기준 조항 → 담당 스킬. 법령·실무기준 색인 사용 | `derived` |
| `cites`, `cited_by` | 스킬 간 원문 인용과 그 역뷰. 기존 그래프의 간선·인용 표기 사용 | `derived` |
| `coverage_tier` | 법령 컬렉션 소속 스킬 → 수록 범위 A·B·C. 카탈로그 사용 | `derived` |
| `renumbered_to` | 구 조문·구 별표 → 동일 법령의 현행 대응. 조문 대응표 또는 별표 사이드카 사용 | `confirmed` |
| `read_with` | 스킬 → 수작업 ‘함께 읽을 스킬’ 목록의 스킬. 읽기 추천 | `derived` |
| `routes_to` | 입구·절차·조회표 → 연결된 스킬·조회표. 명시 상대 링크 사용, 조건은 자동 확정하지 않음 | `candidate` / `confirmed` |
| `precedes` | 스킬·규칙 → 선후 관계의 다음 스킬·규칙 | `confirmed` |
| `delegates_to` | 위임한 조문 → 하위 법령·조문·별표 | `confirmed` |
| `applies_by_analogy` | 준용 근거 조문·조항 → 대상 법령·조문·별표 | `confirmed` |
| `overrides` | 특례 규칙 → 같은 쟁점에서 달리 적용되는 일반 규칙. 특례 쪽에만 등록 | `confirmed` |
| `same_rule` | 스킬 → 같은 조항을 다루는 다른 스킬. 요약 두 개가 모두 정확하다는 뜻은 아님 | `confirmed` |
| `version_at` | 판본·시행일 구간. [별도 연혁 조회 절차](LAW-VERSIONS.md) 사용 | 첫 구현에서는 생성하지 않음 |

`derived`는 기존 색인·그래프·목록에서 재현한 값이고, `candidate`는 검토하지 않은 자동 후보, `confirmed`는 근거를 대조해 작성한 관계다. C층의 준용·특례 문구 후보는 입구 표에만 나타난다. 표의 `○`는 해당 문구의 후보 표지이지 확인된 준용·특례 간선이 아니다.

## 사이드카 작성법

1. 근거를 소유한 스킬 옆에만 `relations.json`을 만든다. [JSON Schema](../tools/relations.schema.json)의 배열 형식을 따른다. 이미 등록된 순방향 간선을 일반 규정 쪽에 다시 쓰지 않는다.
2. `type`, `from`, `to`, `evidence`, `status`를 적는다. `evidence`에는 저장소 상대 `path`, 안정적인 `clause_id`, 지정 범위에서 문자 그대로 뜬 `quote`를 적는다. 법적 의미 간선은 소유 스킬의 `source.md`에 묶는다. 인용 그래프처럼 이미 집계된 간선은 해당 생성 입력의 레코드를 근거로 삼고 더 세밀한 조항을 추정하지 않는다.
3. 준용·위임·특례 등 의미에는 필요한 경우 `decision`, `actor`, `object`, `when`, `source_version`, `note`와 `modality`(`must`, `may`, `must-not`)를 적는다. 조건 필드는 이 버전에서는 사람이 읽는 문장이다. 같은 `type`, `from`, `to`는 한 번만 쓴다. 확정 라우트는 실제 링크 후보를 대체할 수 있으나 없는 경로를 새로 만들 수 없다. 라우팅을 확정할 때는 `when`을 쓰고, `clause_id`에는 출발 문서의 실제 표제, `quote`에는 그 표제 아래 해당 목적지 링크 자체를 포함한 줄의 발췌를 넣는다. 조회표에서 출발할 때는 해당 조회표를 소유한 절차 스킬의 사이드카에 쓴다.

종점 표기:

- 스킬은 `skill/<name>`, 탐색 보조 문서는 `document/<저장소 상대 경로>`(`facets.md`, `terms.md`). A/B/C 수록 범위는 `tier/A`처럼 쓴다.
- 현행 법령은 법령 색인의 `law/<lsId>@<lsiSeq>`를 사용한다. 조문은 `#a82`, 가지번호는 `#a82-2`, 항·호·목은 뒤에 `-p2-i1-m가`처럼 덧붙인다. 별표는 `#annex10`으로 쓴다.
- 실무기준 조항은 색인의 `apps@<admRulSeq>#<조항>`이다. 구 조문·구 별표는 `law/<lsId>@historical#a69` 또는 `#annex4`처럼 구분한다. `historical`은 원문 인용의 옛 번호라는 표지이지 역사 판본이나 시행일을 추정한 값이 아니다. 구 조문은 기존 `stale_citations.json`, 구 별표는 원문 인용을 근거로 한 사이드카에서 등록한다.
- 유형이 허용하는 외부 문서(`external/https://…`)와 `unknown`은 저장소 밖·미확인으로 경고한다. 외부 검증을 위해 네트워크에 접속하지 않는다.

첫 사례는 도로법의 [재결 기간 특례](../laws/public-works-acts/pwa-transport/relations.json), 도시정비법의 [준용과 위임](../laws/urban-redevelopment-act/ura-implementation-measures/relations.json), [어업보상 별표 번호](../appraisal-practice-standards/overlays/compensation/overlay-compensation-rights/relations.json), [감정평가조건 기재](../appraisal-practice-standards/foundations/foundation-engagement/relations.json)에서 볼 수 있다.

## 생성과 검사

법령·실무기준 생성물과 인용 그래프를 먼저 최신으로 맞춘 뒤 `python -I -B tools/relations.py`로 등록부를 갱신한다. `--check`는 쓰지 않고 저장된 생성물의 바이트를 비교한다. `--verbose`로 모든 개별 lint 경고를 볼 수 있다.

- 확정 간선의 잘못된 종점·근거와 중복은 오류다. 미확인 종점, 후보, 수작업 요약의 의심스러운 구 번호는 경고다. 경고 수에는 라우팅 후보 수를 포함하고, 그 후보들은 출력에서 한 줄로 집계한다.
- B층 인용 문맥표의 조문 번호 대응은 해당 실무기준 스킬의 생성 `refs` 및 수록 스킬과 대조한다. 생성 블록 밖의 구 조문·별표는 동일 문단이나 바로 이어지는 하위 목록 항목에서 같은 법령의 현행 번호와 대응 표지를 찾는다. 괄호 안의 번호나 확인 목록도 검사한다. 경고는 현행 대응을 해당 문맥에서 찾지 못했다는 뜻이므로, 적용 지시인지 단순 조회 안내인지는 원문과 대조한다.
- 정적 탐색은 입구·절차·두 조회표에서만 다음 링크를 따른다. 내용 스킬, 인용 블록, 함께 읽기 간선, 사례, README는 우회 경로가 아니다. `facets.md` 서문의 소유 절차(`workflow-appraisal`) 역참조는 사람용 링크로 유지하되 `routes_to`에서 제외한다. 절차에서 조회표로 가는 순방향은 유지한다. 고아는 입구에서 도달하지 못한 스킬, 막다른 길은 어느 내용·규칙 스킬에도 이어지지 않는 탐색 노드다.
- `precedes` 및 `overrides` 순환을 따로 확인한다. 특례는 명시한 `decision`별로 검사한다. 인용과 함께 읽기의 순환은 정상이다.
- `same_rule`의 `target_evidence`는 선택적으로 도착 스킬의 근거를 고정한다(요약 또는 소유 원문; 조항 ID나 `heading:표제`). [선택 SMT](SMT-CONSISTENCY.md)가 도착 쪽에서 `same_rule`을 참조하려면 이 근거가 있어야 한다. 소속 스킬 이름만 같다고 같은 규칙으로 처리하지 않는다.

## 하지 않는 것

인용·추천을 의무나 우선순위로 승격하지 않는다. A/B/C는 수록 범위이지 규범 효력 순위가 아니다. 정적 탐색은 가드 충족이나 개별 사례의 기대 결과를 증명하지 않는다. `same_rule`은 요약의 수치·단서 동치를 검사하지 않는다. 이 등록부는 사실 판단, 역사 판본·경과조치, 미수록 법령·고시·K-IFRS의 적용 여부나 규범의 모순 없음을 인증하지 않는다.
