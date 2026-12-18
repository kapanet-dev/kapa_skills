# Zensical 비배포 비교 (#6)

별도 가상환경에서 저장소 루트 기준으로 실행한다.

```sh
python -m pip install --require-hashes -r requirements-docs.txt
python -m pip install zensical==0.1.7
python -m tools.zensical_pilot
```

첫 줄에 표시한 임시 경로로 로컬 HEAD를 복제하므로 먼저 변경을 커밋한다.
한 번 준비한 입력으로 MkDocs(baseline)와 Zensical(site)을 빌드한다.
시범 HTML의 편집 버튼에만 원본 경로 및 숨김 규칙을 적용하고 페이지 경로와 편집 링크를 대조한다.
검토 후 임시 복제본은 삭제해도 된다. 운영 배포는 MkDocs로 유지한다.
검색 질의, 탐색, 그래프, 반복 성능 측정과 전환 승인은 후속 단계다.
