# Zensical 비배포 비교 (#6)

별도 가상환경에서 저장소 루트 기준으로 실행한다.

```sh
python -m pip install --require-hashes -r requirements-docs.txt
python -m tools.zensical_pilot
```

첫 줄에 표시한 임시 경로로 로컬 HEAD를 복제하므로 먼저 변경을 커밋한다.
한 번 준비한 입력으로 MkDocs(baseline)와 Zensical(site)을 빌드한다.
시범 HTML의 편집 버튼에만 원본 경로 및 숨김 규칙을 적용하고 페이지 경로와 편집 링크를 대조한다.
검토 후 임시 복제본은 삭제해도 된다. Pages와 CI는 준비된 입력에 `python -m tools.zensical_pilot build`를 실행한다. 복귀 시 두 워크플로와 테스트에서 이 명령을 `mkdocs build --strict`로 되돌린다.
검색 질의, 탐색, 그래프, 반복 성능 측정과 전환 승인은 후속 단계다.

## 저장한 결과 재검사

빌드나 서버 실행 없이 다음 두 명령을 독립적으로 사용한다.

```sh
python -m tools.zensical_metrics timing runs.jsonl
python -m tools.zensical_metrics search results.jsonl
```

timing은 기존 bench.py 한 세션의 JSONL 20행을 읽는다. 각 행은
`["mkdocs-1-incremental", 2.1, ["mkdocs", "build", "--dirty"]]` 형식이다.
두 엔진의 1–5회 clean은 --clean, incremental은 MkDocs만 --dirty를 쓴다.
전체와 홈 한 쪽 수정 후 시간(초)의 중앙값, 회차별 증분/전체 비율의 중앙값,
동일 회차 Zensical/MkDocs 증분 비율과 그 중앙값을 출력한다.
이슈 #6 기존 기록은 각각 9.93%, 72.50%, 엔진 간 2.58–49.72배(중앙값 9.44배)다.
기존 로그는 홈 HTML 반영만 확인했다. 새 측정에서는 동일 입력과 환경을 기록하고
수정 표식이 HTML과 검색 결과에 모두 반영됐는지 별도 확인한다.

search는 기존 53/100 중복률과 별개로 실무기준 자산 주제 도달 여부를 검사한다.
동일 커밋 양쪽 UI에서 tools/zensical_metrics.py의 TARGETS 질의별로
사이트 루트 기준 결과 경로를 표시 순서대로 한 줄씩 저장한다. 예시는 가상 값이다.

```json
{"query":"어업권","mkdocs":["appraisal-practice-standards/assets/intangibles/asset-fishery-right/SKILL/"],"zensical":[]}
```

빈 배열은 검색 완료 후 결과 없음이다. 수집 실패 시 해당 행을 생략하면 검사가 실패한다.
표시 순위 5위까지 해당 주제의 입구·SKILL·source 중 첫 일치를 기록한다.
앵커는 무시하고 중복 결과도 순위를 차지한다. hits@5는 성공 건수,
MRR@5는 첫 일치 순위 역수의 20질의 평균이다(미일치 0).
법령 검색이나 다른 관련 주제의 적합성은 별도 검토한다.
