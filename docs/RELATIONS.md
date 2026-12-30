<!-- SPDX-License-Identifier: AGPL-3.0-only -->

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

## 별도 원문이 없는 목적지의 라우팅 확정

`confirmed routes_to`는 출발 문서의 해당 문맥에서 `when`이면 목적지를 **다음에 읽으라는 안내**다. 법적 의무, 우선 적용, 파일을 변경할 권한을 뜻하지 않는다.

- 목적지에 별도 `source.md`가 없으면 (1) `evidence`로 출발 절의 실제 목적지 링크와 이동 조건을, (2) `route_basis`로 목적지의 명시적인 사용 범위 또는 해당 절차 단계를 각각 대조한다. `route_basis`는 이 경우의 확정 라우트에만 필수이며 다른 간선에는 금지한다. 원문 있는 목적지의 기존 확정 간선 186건에는 소급하지 않는다.
- `route_basis`는 저장소 상대 `path`, 실제 표제 `clause_id`, 그 표제의 본문에서 문자 그대로 발췌한 한 줄 또는 그 일부 `quote`다. 서문은 H1 표제를 쓴다. 경로는 등록된 목적지의 `SKILL.md`로 고정한다. `terms.md`·`facets.md`만 등록된 소유자의 `SKILL.md`를 쓰며, 인용에 해당 표로 가는 실제 링크가 있어야 한다. 검토자는 표 서문과 실제 조회 범위도 대조한다.
- 출발 인용과 목적지 인용이 같은 문서이면 독립 근거가 아니다. 생성 블록·코드 예시·제목 자체·다른 절·저장소 밖 경로는 목적지 인용에 쓸 수 없다. `예:`로 시작하는 예시 행(목록 항목 포함)은 인용할 수 없다. 인용 안의 백틱 코드는 내용이 등록된 스킬 이름 또는 등록된 조회표의 저장소 상대 경로와 정확히 일치할 때만 허용한다. 링크 목록, 생성 색인 행, 단순 인용만으로는 확정하지 않는다.
- 검사기는 등록 경로, 소유권, 유일한 제목과 인용 위치를 검사한다. 출발 지시와 목적지 범위가 일치하는지는 검토자가 판단한다. 원문·법적 대조가 필요한 조건, 한쪽에서만 추정한 조건, 좁히면 빠지는 독립 용도가 해소되지 않으면 `candidate`를 유지한다. 조건을 만족하지 않는 사례와 색인 미등재도 법령이나 조항의 부재를 뜻하지 않는다.

## 종점 표기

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

## 라우팅 후보 검토 기록 (#7)

기준 커밋 4f2edaf의 `docs/relations.json`에서 `type=routes_to`와 `status=candidate`를 동시에 만족하는 출발·목적지 쌍은 15개다. **15개 모두 후보 유지, 승격 0개**다.
[기존 검토 #11](https://github.com/kapanet-dev/kapa_skills/pull/11)은 확정 210개와 후보 15개를 보고했다. 항목별 원복 여부는 그 기록에서 확인되지 않는다. 아래는 이번 대조 판단이다. 문맥이 맞는 경우에도 링크와 사용 범위만으로 이동 조건을 새로 확정하지 않았다.

링크는 기준 커밋의 출발 인용과 목적지 본문을 가리킨다. 표는 소유자의 링크 행을 가리킨다. 갱신 시 위 필터로 출발·목적지 쌍을 다시 집계한다. 건수와 함께 기준 커밋 대비 추가·제거된 쌍을 기록한다. 건수가 같아도 쌍이 다르면 변경된 쌍을 각각 검토한다. 각 출발 절의 다른 링크 용례와 목적지 범위까지 확인한 뒤 위 이중 대조 규칙을 적용한다.

| 출발 | 목적지 | 유지 근거 | 재검토 조건 |
| --- | --- | --- | --- |
| [00-kapa-start](https://github.com/kapanet-dev/kapa_skills/blob/4f2edaf80d104e385b645691e322712b15a6793e/00-kapa-start/SKILL.md#L14) | [00-practice-standards-start](https://github.com/kapanet-dev/kapa_skills/blob/4f2edaf80d104e385b645691e322712b15a6793e/appraisal-practice-standards/00-practice-standards-start/SKILL.md#L9) | 의뢰 처리·기준 찾기의 기본 입구다. ‘대부분’은 모든 업무를 포괄하지 않는다. | 의뢰 처리와 조항 찾기를 모두 보존하고 법령만 찾는 경우를 제외해 대조한다. |
| [00-kapa-start](https://github.com/kapanet-dev/kapa_skills/blob/4f2edaf80d104e385b645691e322712b15a6793e/00-kapa-start/SKILL.md#L39) | [skill-reading-rules](https://github.com/kapanet-dev/kapa_skills/blob/4f2edaf80d104e385b645691e322712b15a6793e/rules/skill-reading-rules/SKILL.md#L8) | 모든 읽기 작업에 공통 적용된다. 적용 범위만으로 읽는 순서까지 정해지지 않는다. | 공통 규칙을 언제 먼저 열어야 하는지 출발 지시로 확인한다. |
| [00-laws-start](https://github.com/kapanet-dev/kapa_skills/blob/4f2edaf80d104e385b645691e322712b15a6793e/laws/00-laws-start/SKILL.md#L18) | [00-nlp-start](https://github.com/kapanet-dev/kapa_skills/blob/4f2edaf80d104e385b645691e322712b15a6793e/laws/national-land-planning-act/00-nlp-start/SKILL.md#L9) | 용도지역부터 개발행위까지 여러 주제를 열거한다. 목적지는 위임 조문을 주제별로 묶는다. | 각 열거 주제를 목적지 지도와 대조하고 개별 허가 판단과 탐색을 구분한다. |
| [00-laws-start](https://github.com/kapanet-dev/kapa_skills/blob/4f2edaf80d104e385b645691e322712b15a6793e/laws/00-laws-start/SKILL.md#L20) | [00-rel-start](https://github.com/kapanet-dev/kapa_skills/blob/4f2edaf80d104e385b645691e322712b15a6793e/laws/related-provisions/00-rel-start/SKILL.md#L9) | 출발은 시행규칙을 통칭하지만 수록 범위는 실무기준과 시행규칙 제5장의 번호 인용분이다. | 제5장 밖 인용과 다른 법령의 전문 조회를 제외하는 조건을 양쪽에 명시한다. |
| [00-practice-standards-start](https://github.com/kapanet-dev/kapa_skills/blob/4f2edaf80d104e385b645691e322712b15a6793e/appraisal-practice-standards/00-practice-standards-start/SKILL.md#L65) | [00-laws-start](https://github.com/kapanet-dev/kapa_skills/blob/4f2edaf80d104e385b645691e322712b15a6793e/laws/00-laws-start/SKILL.md#L8) | 원문 위치 안내다. 법령 입구는 컬렉션을 고르는 곳이므로 모든 평가에서 넘어갈 이유는 없다. | 관계법규 원문 조회가 필요한 시점을 링크 문맥에서 확인한다. |
| [00-practice-standards-start](https://github.com/kapanet-dev/kapa_skills/blob/4f2edaf80d104e385b645691e322712b15a6793e/appraisal-practice-standards/00-practice-standards-start/SKILL.md#L15) | [workflow-appraisal](https://github.com/kapanet-dev/kapa_skills/blob/4f2edaf80d104e385b645691e322712b15a6793e/appraisal-practice-standards/workflows/workflow-appraisal/SKILL.md#L8) | 평가 수행과 의뢰 처리 범위는 맞는다. 의뢰서만으로 수임 판단이 끝났다고 볼 수 없다. | 혼합 의뢰의 수임 판단 순서와 가액 산정·계획 용도를 함께 검토한다. |
| [00-pwa-start](https://github.com/kapanet-dev/kapa_skills/blob/4f2edaf80d104e385b645691e322712b15a6793e/laws/public-works-acts/00-pwa-start/SKILL.md#L25) | [workflow-compensation-chain](https://github.com/kapanet-dev/kapa_skills/blob/4f2edaf80d104e385b645691e322712b15a6793e/laws/workflow-compensation-chain/SKILL.md#L8) | ‘연결 절차 전체’는 참조 목록이다. 목적지는 세 층을 잇고 역방향도 다룬다. | 단일 근거법 조회를 넘어 연결 추적이 필요한 조건을 명시한다. |
| [lookup-clause](https://github.com/kapanet-dev/kapa_skills/blob/4f2edaf80d104e385b645691e322712b15a6793e/appraisal-practice-standards/workflows/lookup-clause/SKILL.md#L12) | [terms.md](https://github.com/kapanet-dev/kapa_skills/blob/4f2edaf80d104e385b645691e322712b15a6793e/appraisal-practice-standards/workflows/lookup-clause/SKILL.md#L19) | 용어 검색 지시는 있지만 생성 색인과 연결한 문서가 표 소유자 자신이다. | 별도 출발 문서의 검색 지시와 소유자 링크를 확보하고 미등재 처리도 확인한다. |
| [lookup-clause](https://github.com/kapanet-dev/kapa_skills/blob/4f2edaf80d104e385b645691e322712b15a6793e/appraisal-practice-standards/workflows/lookup-clause/SKILL.md#L38) | [skill-reading-rules](https://github.com/kapanet-dev/kapa_skills/blob/4f2edaf80d104e385b645691e322712b15a6793e/rules/skill-reading-rules/SKILL.md#L8) | 대조 내용을 남길 때 인용·판본 규칙을 참조한다. 선택적 기록 예시와 공통 적용 범위가 다르다. | 기록 여부와 독립적으로 인용 형식·판본 확인을 지시하는 문맥을 대조한다. |
| [workflow-appraisal](https://github.com/kapanet-dev/kapa_skills/blob/4f2edaf80d104e385b645691e322712b15a6793e/appraisal-practice-standards/workflows/workflow-appraisal/SKILL.md#L97) | [terms.md](https://github.com/kapanet-dev/kapa_skills/blob/4f2edaf80d104e385b645691e322712b15a6793e/appraisal-practice-standards/workflows/lookup-clause/SKILL.md#L19) | 출발은 조항 번호 찾기이고 소유자 지시는 낱말 검색이다. 색인은 정의·일부 제목·별칭을 담는다. | 번호 검색 범위와 미등재 시 원문 제목 검색을 소유자 설명과 대조한다. |
| [workflow-appraisal](https://github.com/kapanet-dev/kapa_skills/blob/4f2edaf80d104e385b645691e322712b15a6793e/appraisal-practice-standards/workflows/workflow-appraisal/SKILL.md#L25) | [facets.md](https://github.com/kapanet-dev/kapa_skills/blob/4f2edaf80d104e385b645691e322712b15a6793e/appraisal-practice-standards/workflows/workflow-appraisal/SKILL.md#L25) | 분류값을 스킬로 바꾸는 내부 조회표다. 출발과 소유자가 같고 표 자체도 진입점을 배제한다. | 독립 문서에서 F1–F3 조회를 지시하는 링크가 생기면 표 범위와 대조한다. |
| [workflow-compensation-chain](https://github.com/kapanet-dev/kapa_skills/blob/4f2edaf80d104e385b645691e322712b15a6793e/laws/workflow-compensation-chain/SKILL.md#L31) | [00-lca-start](https://github.com/kapanet-dev/kapa_skills/blob/4f2edaf80d104e385b645691e322712b15a6793e/laws/land-compensation-act/00-lca-start/SKILL.md#L9) | 사업인정·재결·보상항목·이의신청은 시작 단서다. 목적지는 위임 관계별 지도다. | 네 단서를 각각 지도와 대조하고 개별 사업법 특례 확인이 필요한 경우를 구분한다. |
| [workflow-compensation-chain](https://github.com/kapanet-dev/kapa_skills/blob/4f2edaf80d104e385b645691e322712b15a6793e/laws/workflow-compensation-chain/SKILL.md#L26) | [00-pwa-start](https://github.com/kapanet-dev/kapa_skills/blob/4f2edaf80d104e385b645691e322712b15a6793e/laws/public-works-acts/00-pwa-start/SKILL.md#L10) | 편입 사례로 법률명을 찾지만 색인은 A층을 제외한 별표 법률만 다룬다. | 법률명과 색인 등재를 확인하고 A층 및 미등재 사건의 경로를 분리한다. |
| [workflow-compensation-chain](https://github.com/kapanet-dev/kapa_skills/blob/4f2edaf80d104e385b645691e322712b15a6793e/laws/workflow-compensation-chain/SKILL.md#L32) | [workflow-appraisal](https://github.com/kapanet-dev/kapa_skills/blob/4f2edaf80d104e385b645691e322712b15a6793e/appraisal-practice-standards/workflows/workflow-appraisal/SKILL.md#L18) | 보상액 평가 의뢰에는 직접 지시가 있다. 편입 사실만으로 F1을 확정할 수 없다. | 실제 산정 의뢰와 목적지 F1 질문을 대조하고 단순 절차 문의를 제외한다. |
| [workflow-report-review](https://github.com/kapanet-dev/kapa_skills/blob/4f2edaf80d104e385b645691e322712b15a6793e/appraisal-practice-standards/workflows/workflow-report-review/SKILL.md#L19) | [workflow-appraisal](https://github.com/kapanet-dev/kapa_skills/blob/4f2edaf80d104e385b645691e322712b15a6793e/appraisal-practice-standards/workflows/workflow-appraisal/SKILL.md#L44) | 검토 중 복수 특칙 또는 복수 물건이면 일부 단계만 빌린다. 특칙 처리 한 줄은 복수 물건을 포괄하지 않는다. | 2단계와 2-1단계를 각각 대조해 두 용도를 보존하고 평가 전체 재수행을 제외한다. |
