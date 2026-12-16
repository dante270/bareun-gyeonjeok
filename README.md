# 바른건축견적연구소 랜딩페이지

건축주가 받은 시공사 견적서를 무료로 진단해 주는 서비스의 정적 사이트입니다.
서버·DB가 필요 없고, GitHub Pages에 그대로 올라갑니다.

- 배포 주소: https://bareungyeonjeok.co.kr/
- 메인(견적 진단): `index.html`
- 기준표(평당가 상·중·하·지역): `standards.html`
- 구성: 두 페이지 + `assets/` (style.css, app.js, standards.js, 이미지)

## 페이지

### 1. `index.html` — 메인 랜딩

1. 히어로 — "시공사 견적서, 도장 찍기 전에 딱 1번만 팩트체크 받으세요" + 추가공사비 차단 메시지
2. 3대 체크 포인트 — 과다 청구 단가 / 공사 중 추가금 위험(누락 공종) / 계약서 독소조항
3. 최근 접수 · 검토 현황 — 실제 확인·검토한 익명 건을 상태 배지(`검토 완료` / `단가 대조중` / `접수 확인`)와 함께 보여주는 보드. `assets/app.js`의 `RECENT_REQUESTS` 배열을 렌더링(가짜 실시간 데이터 금지)
4. 최근 견적 검토 사례 · 진행 현황 — 익명 실사례 4건(검토 완료 3 · 진행 중 1)
5. 검토 주체 — 시공·적산·공무·분쟁 검토 실무 근거
6. 샘플 리포트 미리보기 — `assets/sample-report.png` 클릭 시 확대 모달
7. 30초 간이 적정가 계산기 — 12종 공사유형 × 평수, 계산기 아래에 기준표 안내 링크
8. 무료 견적 진단 신청 폼 — 예상 공사 규모·보유 자료 필터 → 요약 복사 · 메일(mailto) · 인스타 DM
9. 진행 절차 · FAQ · 최종 CTA · 푸터

### 2. `standards.html` — 평단가 상·중·하 · 지역별 기준표

1. **같은 평수·같은 구조, 다른 스펙** — 철골조 공장 100평 / RC조 근생 60평 / 인테리어 30평 3사례로
   하·중·상 총액 차이와 5대 차이(외장·단열 / 창호·기밀 / 바닥·마감 / 전기·설비 여유 / 내구·방수·후레싱)를
   표와 참고 이미지로 나란히 비교, "싸 보이는 견적이 나중에 청구서로 돌아온다"는 정리
2. **지역 보정** — 수도권 +8% / 부산·울산·경남 100%(기준) / 대구·경북·충청 -3% / 호남·강원 -1% / 제주·도서 +20%.
   권역을 고르면 페이지의 모든 평당가·총액이 함께 바뀜
3. **유형별 상·중·하** — 12개 공사유형 선택 → 등급별 평당가, 평수 입력 시 등급별 총액,
   등급을 가르는 자재·공법 표, 유형별 참고 이미지, "이 조건으로 무료 견적 진단 신청" 링크
4. **12유형 한눈에 보기** — 12종 × 하·중·상 요약표(권역 보정 반영)
5. **등급별 시공 참고 이미지** — 6장, 각 이미지에 "대표 참고 이미지" 고지
6. **이 표를 읽는 법** — 포함/제외 항목, 등급 기준, 참고 기준 고지, FAQ

## 자주 고치는 곳

| 무엇을 | 어디를 |
|---|---|
| 평당 개산 단가(메인 계산기), 참고 사례 문구 | `assets/app.js` 상단 `TYPES` |
| 기준표의 유형별 하·중·상 단가, 지역 보정률, 스펙 표 내용 | `tools/build_standards.py` 상단 `REGIONS` · `GROUPS` · `SPEC_CASES` → `python3 tools/build_standards.py` |
| 자동 접수(웹훅) 주소 | `assets/app.js` 상단 `CONFIG.SUBMIT_WEBHOOK_URL` |
| 최근 접수·검토 현황 목록 | `assets/app.js` 상단 `RECENT_REQUESTS` (실제 확인 건만 수기 입력) / 구글 시트 JSON 주소는 `CONFIG.RECENT_REQUESTS_URL` |
| 받는 메일 주소·인스타 핸들 | `assets/app.js` `CONFIG` + `index.html`의 `mailto:` 링크 |
| 신청 폼 항목 | `index.html` `#applyForm` |
| 디자인 색·간격 | `assets/style.css` 맨 위 `:root` |

> 기준표 숫자는 `tools/build_standards.py`에서 생성합니다. 생성된 `standards.html`을 직접 고쳐도 되지만,
> 다시 생성하면 스크립트 값으로 덮어써집니다. 하·상 단가는 메인 계산기 `TYPES`의 min/max와 맞춰 두었습니다.

### 신청 자동 접수 켜기

`assets/app.js`의 `SUBMIT_WEBHOOK_URL`에 JSON(POST)을 받는 주소를 넣으면,
신청서 제출 시 아래 형태로 전송됩니다. (Google Apps Script 웹앱, Formspree, Zapier, Make 등)

```json
{
  "name": "...", "phone": "...", "site": "...",
  "ctype": "...", "scale": "1억 원 ~ 3억 원", "docs": ["시공사 견적서 보유"], "amount": "...", "memo": "...",
  "page": "https://bareungyeonjeok.co.kr/",
  "sent_at": "2026-12-15T02:00:00.000Z",
  "source": "bareun-landing"
}
```

비워 두면 전송하지 않고, 화면의 `요약 복사 · 메일로 보내기 · 인스타 DM`만 동작합니다.

### 최근 접수 · 검토 현황 목록

`index.html`의 `#requests` 보드는 `assets/app.js` 상단 `RECENT_REQUESTS` 배열로 그립니다.
항목 형식은 `{ status: 'done' | 'checking' | 'received', place, summary, tags }`이며, **실제로 확인·검토한 건만** 적습니다(상호·지번·실명 제외).
`CONFIG.RECENT_REQUESTS_URL`에 JSON 배열을 돌려주는 주소(Google Apps Script 웹앱 등)를 넣으면 그 목록으로 자동으로 바뀌고, 실패하면 수기 목록을 그대로 유지합니다.

### 두 페이지 사이 조건 전달

기준표의 "이 조건으로 무료 견적 진단 신청" 버튼은 조건을 쿼리로 넘깁니다.

```
index.html?type=rc_house&area=150&region=busan#apply
```

`index.html`은 이 값을 읽어 계산기 공사유형·평수, 신청서의 공사 종류·현장 지역을 미리 채웁니다.

### 캐시 무효화

`style.css` / `app.js` / `standards.js`를 고치면 두 HTML의 `?v=` 값을 함께 올립니다. (현재 style `20261216g` / app `20261216g` / standards `20261216b`)

## 문의 채널

이 사이트는 브랜드명 `바른건축견적연구소`, 인스타 `@bareun_gyeonjeok`,
메일 `bareun.gyeonjeok@gmail.com` 외의 정보를 노출하지 않습니다(중립성 유지).
