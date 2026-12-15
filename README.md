# 바른견적연구소 랜딩페이지

건축주가 받은 시공사 견적서를 무료로 진단해 주는 서비스의 단일 페이지 랜딩사이트입니다.
정적 파일만으로 동작하며, 서버·DB가 필요 없습니다.

- 배포 주소: https://dante270.github.io/bareun-gyeonjeok/
- 구성: `index.html` + `assets/` (style.css, app.js, 이미지)

## 섹션

1. 히어로 — "시공사 견적서, 도장 찍기 전에 딱 1번만 팩트체크 받으세요" + 추가공사비 차단 메시지
2. 3대 체크 포인트 — 과다 청구 단가 / 공사 중 추가금 위험(누락 공종) / 계약서 독소조항
3. 최근 견적 검토 사례 · 진행 현황 — 익명 실사례 4건(검토 완료 3 · 진행 중 1), 배지·적발 포인트
4. 검토 주체 — 시공·적산·공무·분쟁 검토 실무 근거
5. 샘플 리포트 미리보기 — `assets/sample-report.png` 클릭 시 확대 모달
6. 30초 간이 적정가 계산기 — 경량철골 창고 / 철골조 공장 / 철골조 근생 / 주거 올수리 × 평수
7. 무료 견적 진단 신청 폼 — 예상 공사 규모·보유 자료 필터 → 요약 복사 · 메일(mailto) · 인스타 DM
8. 진행 절차 · FAQ · 최종 CTA · 푸터

## 자주 고치는 곳

| 무엇을 | 어디를 |
|---|---|
| 평당 개산 단가, 참고 사례 문구 | `assets/app.js` 상단 `TYPES` |
| 자동 접수(웹훅) 주소 | `assets/app.js` 상단 `CONFIG.SUBMIT_WEBHOOK_URL` |
| 받는 메일 주소·인스타 핸들 | `assets/app.js` `CONFIG` + `index.html`의 `mailto:` 링크 |
| 신청 폼 항목 | `index.html` `#applyForm` |
| 공사 규모 구간·보유 자료 선택지 | `index.html` `#fScale` · `input[name="docs"]` + `assets/app.js` `SCALE_*` |
| 디자인 색·간격 | `assets/style.css` 맨 위 `:root` |

### 신청 자동 접수 켜기

`assets/app.js`의 `SUBMIT_WEBHOOK_URL`에 JSON(POST)을 받는 주소를 넣으면,
신청서 제출 시 아래 형태로 전송됩니다. (Google Apps Script 웹앱, Formspree, Zapier, Make 등)

```json
{
  "name": "...", "phone": "...", "site": "...",
  "ctype": "...", "scale": "1억 원 ~ 3억 원", "docs": ["시공사 견적서 보유"], "amount": "...", "memo": "...",
  "page": "https://dante270.github.io/bareun-gyeonjeok/",
  "sent_at": "2026-12-15T02:00:00.000Z",
  "source": "bareun-landing"
}
```

비워 두면 전송하지 않고, 화면의 `요약 복사 · 메일로 보내기 · 인스타 DM`만 동작합니다.

## 문의 채널

이 페이지는 브랜드명 `바른견적연구소`, 인스타 `@bareun_gyeonjeok`,
메일 `kymin8112@gmail.com` 외의 정보를 노출하지 않습니다(중립성 유지).
