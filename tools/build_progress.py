#!/usr/bin/env python3
# progress.html — 1~9-11단계(V1~V31) 기준으로 본문 섹션 교체 (CSS·헤더·푸터는 그대로)
import io, sys

P = "progress.html"
src = io.open(P, encoding="utf-8").read()

HERO = '''  <section class="std-hero">
    <div class="wrap std-hero__inner">
      <p class="eyebrow">시스템 구축 진행 현황 · 2026-12-27 기준</p>
      <h1>견적 검증 시스템,<br><span class="hl">1~9-11단계</span> 완료<br><span class="hl2">상용화 전 점검</span> 단계</h1>
      <p class="std-hero__sub">
        통합 공종분류부터 상품 구성·접수·결제 설계까지 시제품 V1~V31 작업을 마쳤고,
        2026-12-27 V32에서 무료 1차 경고등 경계·확정 가격표·샘플 Before/After로 홈페이지를 개편했습니다.
        실제 유료 판매 전에 남은 핵심 과제 8가지를 10~14단계 로드맵으로 정리했습니다.
        홈페이지 직접 연결(9-12단계)은 대표 요청으로 보류한 상태입니다.
      </p>
      <ul class="std-hero__meta">
        <li>기준 시각 2026-12-27</li>
        <li>시제품 V1~V32 완료</li>
        <li>현장명·단가 금액 비공개</li>
      </ul>

      <nav class="std-jump" aria-label="페이지 목차">
        <a href="#summary">① 전체 요약</a>
        <a href="#stages">② 단계별 진행</a>
        <a href="#coverage">③ 검증 정확도</a>
        <a href="#todo">④ 남은 과제</a>
      </nav>
    </div>
  </section>

'''

SUMMARY = '''  <!-- ============ 1. 전체 요약 ============ -->
  <section class="section section--soft" id="summary">
    <div class="wrap">
      <div class="section-head">
        <p class="eyebrow">1. 전체 요약</p>
        <h2>지금 어디까지 왔는지</h2>
        <p>시제품 <b>1~9-11단계(V1~V32)</b>를 마쳤고, 유료 판매 전에 <b>핵심 과제 8가지</b>가 남아 있습니다.</p>
      </div>

      <div class="pg-summary">
        <div class="pg-card is-live">
          <p class="pg-card__k">완료 · 2026-12-27</p>
          <p class="pg-card__v">1~9-11단계</p>
          <p class="pg-card__d">시제품 V1~V32. 검증 엔진과 단가 DB, 상품 구성·접수·결제 체험, 수익구조·브랜드 신뢰 설계, 무료 1차 경고등 경계·확정 가격표·샘플 Before/After 개편까지 마쳤습니다.</p>
        </div>
        <div class="pg-card">
          <p class="pg-card__k">남은 것</p>
          <p class="pg-card__v">핵심 과제 8가지</p>
          <p class="pg-card__d">단가 데이터 실제 연동, AI 검증 정확도 실전 검증, 서버·보안·개인정보, 약관·환불 기준, 유료 판매시험.</p>
        </div>
        <div class="pg-card">
          <p class="pg-card__k">로드맵</p>
          <p class="pg-card__v">10~14단계</p>
          <p class="pg-card__d">단가 고도화 → AI 자동검증 엔진 → 실제 현장 정확도 검증 → 안정화·보안 → 실전 운영·사업성 검증.</p>
        </div>
      </div>

      <ul class="pg-count">
        <li><b>V1~V32</b><span>시제품 버전</span></li>
        <li><b>1,862행</b><span>확보 세부 공종(현장 8곳)</span></li>
        <li><b>8가지</b><span>남은 상용화 과제</span></li>
      </ul>
    </div>
  </section>

'''

STAGES = '''  <!-- ============ 2. 단계별 진행 내역 ============ -->
  <section class="section" id="stages">
    <div class="wrap">
      <div class="section-head">
        <p class="eyebrow">2. 단계별 진행 내역</p>
        <h2>단계마다 무엇을 만들었고,<br>무엇이 남았는지</h2>
        <p>버전(V1~V32)은 내부 시제품 번호입니다. 아래 내용은 완료된 작업과 실제 측정값만 적었습니다.</p>
      </div>

      <div class="pg-stages">

        <article class="pg-stage is-done">
          <div class="pg-stage__head">
            <span class="pg-stage__no">1~7단계</span>
            <span class="badge badge--done">완료 · V1~V8</span>
          </div>
          <h3>검증 엔진 시제품 — 공종분류부터 보고서·대시보드까지</h3>
          <p class="pg-stage__sub">견적서를 넣으면 표준화 → 단가 대조 → 오류·누락 검증 → 보고서·질의서까지 나오는 흐름을 완성했습니다.</p>
          <ul class="case__points">
            <li><b>통합 공종분류</b> — 업체마다 다르게 적는 공종 이름을 같은 기준으로 정리</li>
            <li><b>품목·규격 표준화</b> — 자재·규격 표기를 비교 가능한 형태로 통일</li>
            <li><b>단가 DB 갱신 관리</b> — 표준품셈·시중노임·자재 시세 기준 단가 DB와 갱신 절차</li>
            <li><b>오류·누락 검증</b> — 단가 오기·물량 누락·공종 누락을 항목 단위로 표시</li>
            <li><b>견적서 자동 추출</b> — 내역서·견적서에서 항목·규격·수량·단가를 뽑아내는 구조</li>
            <li><b>건축주 보고서·업체별 질의서</b> — 타사 금액·내부 단가를 가린 상태로 리포트와 질문지 생성</li>
            <li><b>대표자 관리자 대시보드</b> — 검증 결과·진행 상태를 한 화면에서 관리</li>
          </ul>
          <ul class="pg-chips">
            <li>공종 표준화</li>
            <li>단가 DB</li>
            <li>오류·누락 검증</li>
            <li>자동 추출</li>
            <li>리포트·질의서</li>
            <li>관리자 대시보드</li>
          </ul>
        </article>

        <article class="pg-stage is-done">
          <div class="pg-stage__head">
            <span class="pg-stage__no">8~8-3단계</span>
            <span class="badge badge--done">완료 · V9~V12</span>
          </div>
          <h3>실전 단가 DB — 현장 8곳 1,862행 · 자재 57종 · AI 품명 매칭</h3>
          <p class="pg-stage__sub">단가 DB를 실제 현장 기준으로 넓히고, 업체마다 다른 표기를 AI로 묶는 구조를 붙였습니다.</p>
          <ul class="case__points">
            <li>실제 현장 <b>8곳(1,862행)</b> 실행단가 확보</li>
            <li>유통물가 자재 <b>30종</b> + 인테리어 소매 자재 <b>27종</b> = <b>57종</b> 시세 대조 자료</li>
            <li>AI 품명·규격 매칭 — 이표기를 묶어 <b>공종 일치 93.7%</b></li>
            <li>외부 단가(조달청·LH·표준품셈·물가정보·유통물가·거래가격) 연동 구조 설계</li>
          </ul>
          <ul class="pg-chips">
            <li>현장 8곳</li>
            <li>1,862행</li>
            <li>자재 57종</li>
            <li>AI 이표기 매칭</li>
            <li>외부 단가 연동</li>
          </ul>
        </article>

        <article class="pg-stage is-done">
          <div class="pg-stage__head">
            <span class="pg-stage__no">8-4~8-9단계</span>
            <span class="badge badge--done">완료 · V13~V18</span>
          </div>
          <h3>도면·견적·계약 3자 교차검증과 최종본 발행 차단</h3>
          <p class="pg-stage__sub">견적서 하나만 보던 단계에서, 도면·계약서까지 함께 맞춰 보는 단계로 넓혔습니다.</p>
          <ul class="case__points">
            <li>도면·견적서·계약서 <b>3자 교차검증</b> — 실전 현장 3곳으로 시험</li>
            <li>이미지로 된 마감표의 <b>구조 검출</b></li>
            <li><b>추가예산·위험도 산정</b> — 누락 공종이 계약 뒤 얼마로 돌아올지 계산</li>
            <li>대표자 승인 전 <b>최종본 발행 차단</b> — 검토 없이 나가는 것을 막는 절차</li>
          </ul>
        </article>

        <article class="pg-stage is-done">
          <div class="pg-stage__head">
            <span class="pg-stage__no">9-1~9-2단계</span>
            <span class="badge badge--done">완료 · V19~V20</span>
          </div>
          <h3>상품 구성과 고객 접수·관리자 시스템</h3>
          <p class="pg-stage__sub">검증 결과물을 어떤 단위로, 얼마에 받을지 정하고 접수 창구를 만들었습니다.</p>
          <ul class="case__points">
            <li><b>상품 4종 + 별도(초안)</b> — 무료 1차 진단(0원) / 견적 1부 검토(11만) / 2개사 견적 비교(22만) / 도면·계약 대조(44만), 범위를 넘는 작업은 별도 견적 → <b>2026-12-27 V32에서 확정 가격표</b>(무료 1차 경고등 0원 · 정밀 견적+특약 방어 30만 · 2개사 비교+특약 방어 40만 · 시공 중 현장 기성 검수 1회 40만/3회 100만 · 하자·분쟁 기술 리포트 80만~, VAT 별도)로 개편</li>
            <li>상품마다 자료 범위를 못 박음 — 내역 행수·도면 쪽수·계약서 쪽수·지정 공종 수</li>
            <li><b>고객 접수 시스템</b> — 신청 → 자료 첨부 → 접수번호·조회키 발급 → 진행 상태 조회</li>
            <li>관리자 화면에서 접수·진행 상태 관리</li>
          </ul>
          <div class="pg-callout">
            <b>주의</b> — 접수 시스템 V20은 로컬 시험용입니다. 실제 결제·서버·개인정보 보호 체계는 아직 붙이지 않았습니다.
          </div>
        </article>

        <article class="pg-stage is-done">
          <div class="pg-stage__head">
            <span class="pg-stage__no">9-3~9-7단계</span>
            <span class="badge badge--done">완료 · V21~V25</span>
          </div>
          <h3>결제·환불 체험, 고객 결과실, 대표자 일괄 검토</h3>
          <p class="pg-stage__sub">돈이 오가는 흐름과 결과물 전달 화면을 미리 만들어 봤습니다.</p>
          <ul class="case__points">
            <li><b>결제·환불 흐름 체험</b>(V22) — 결제 전 안내·동의·환불 조건 문구 정리</li>
            <li><b>고객 결과실</b>(V23) — 건축주가 자기 검토 결과만 보는 화면</li>
            <li><b>대표자 일괄분석·검토</b>(V24) — 여러 건을 한 번에 확인하는 화면</li>
            <li><b>스캔 단가 검증·원본 대조</b>(V25) — 스캔 견적서의 숫자를 원본과 맞춰 보는 절차</li>
          </ul>
        </article>

        <article class="pg-stage is-done">
          <div class="pg-stage__head">
            <span class="pg-stage__no">9-8~9-9단계</span>
            <span class="badge badge--done">완료 · V26~V27</span>
          </div>
          <h3>1인 운영 사업성과 수익구조 재설계</h3>
          <p class="pg-stage__sub">혼자 돌려도 남는 구조인지 계산해 보고, 상품 가격 구조를 다시 짰습니다.</p>
          <ul class="case__points">
            <li>무료 진단에 건당 15분이 들면 적자 → <b>무료는 대표 개입 없는 AI 자가점검</b>으로 분리해야 흑자</li>
            <li>기존가 기준 <b>손익분기 월 유료 11건</b></li>
            <li>1인 운영(월 60시간·한도 28건) 시뮬레이션 — 대안 가격안 적용 시 한도 내 최대 수익 <b>427만 원</b>(기존안 143만 원)</li>
            <li>다만 경쟁력 검토(9-10단계) 결과 <b>기존 시범가 유지</b>로 결론 → 2026-12-27 <b>확정 가격표(V32)</b>로 개편</li>
          </ul>
        </article>

        <article class="pg-stage is-live">
          <div class="pg-stage__head">
            <span class="pg-stage__no">9-10~9-11단계</span>
            <span class="badge badge--live">완료 · V28~V31</span>
          </div>
          <h3>가격 결론과 브랜드 신뢰 설계</h3>
          <p class="pg-stage__sub">경쟁사 가격을 조사해 시범가를 확정하고, 홈페이지에 쓸 카피와 원칙을 정리했습니다.</p>
          <ul class="case__points">
            <li><b>경쟁사 조사</b> — 무료 AI 검증, 10~33만 원대 외주 검증, 8~33만 원대 기술사 검증 확인</li>
            <li><b>가격 결론</b> — 일괄 인상 대신 <b>11만·22만·44만 원 시범가 유지</b> (2026-12-27 V32에서 확정 가격표로 개편)</li>
            <li><b>동일 조건 비교 사례</b>(V28) — 최초 금액이 1,000만 원 낮아도 별도 항목을 더하면 실질 500만 원 이상 비싸지는 사례와 문구 정리</li>
            <li><b>브랜드 신뢰 설계</b>(V29) — 슬로건·신뢰 문구·공정성 원칙 정리</li>
            <li><b>정체성·공정성 문구 통일</b>(V30) — 첫 화면 배지·부제와 푸터 운영 표기를 '건축주 편 독립 견적검증'으로 정리</li>
            <li><b>첫 화면 건축주 눈높이 개편</b>(V31) — '처음 건축하려는데, 이 시공비가 맞는지 걱정이시죠?'로 히어로 카피를 바꾸고, 3버튼 동선을 처음 건축하는 분의 상황 문장으로 풀어 씀. 웹뷰 강제 다크(배경 검정) 방지도 보강</li>
          </ul>
          <div class="pg-callout">
            <b>9-12단계(홈페이지 직접 연결)는 보류</b> — 대표 요청으로 접수 시스템을 홈페이지에 직접 붙이지 않았습니다. 현재 홈페이지는 신청서 요약을 메일·인스타 DM으로 보내는 방식입니다.
          </div>
        </article>

        <article class="pg-stage is-live">
          <div class="pg-stage__head">
            <span class="pg-stage__no">V32 · 2026-12-27</span>
            <span class="badge badge--live">완료 · 가격·무료 경계·샘플 개편</span>
          </div>
          <h3>무료 1차 ‘경고등’ 선 긋기 · 확정 가격표 · 샘플 Before/After</h3>
          <p class="pg-stage__sub">무료로 어디까지 보여줄지 선을 긋고, 확정 가격표(VAT 별도)로 홈페이지를 개편했습니다.</p>
          <ul class="case__points">
            <li><b>무료 1차 경고등</b> — 무료는 <b>평당가 위치(하·중·상)와 위험 신호 영역·개수(경고등)</b>까지. 항목별 차액·시공사 협상 질문지·추가비 차단 특약 문구·계약서 독소조항 점검은 유료 리포트로 분리</li>
            <li><b>유료 가격표 확정(VAT 별도)</b> — 정밀 견적 + 특약 방어(1부 기준) 30만 원 / 2개사 비교 + 특약 방어 40만 원 / 시공 중 현장 기성 검수 1회 40만 원·3회 패키지(착공·골조·마감) 100만 원(부울경 기준) / 하자·분쟁 기술 리포트 80만 원~</li>
            <li><b>샘플 Before/After</b> — 무료 1차 경고등 4건 탐지 → 유료 정밀 검토·특약 적용 후 추가비 약 2,400만 원 방어 예시 + 추가비 차단 특약 문구 1줄 맛보기</li>
            <li><b>약관·신청 폼 연동</b> — terms.html 제3조 서비스 표·제6조 환불 예시를 새 가격에 맞추고 개정일 2026-12-27, 신청서 검토 종류·안내 문구 연동</li>
          </ul>
        </article>

      </div>

      <p class="pg-foot">
        ※ 이 페이지는 내부 진행 확인용입니다. 공개 저장소에 올라가는 페이지이므로 현장명·거래처·내부 단가 금액은 적지 않았습니다.
      </p>
    </div>
  </section>

'''

COVERAGE = '''  <!-- ============ 3. 검증 정확도 ============ -->
  <section class="section section--soft" id="coverage">
    <div class="wrap">
      <div class="section-head">
        <p class="eyebrow">3. 검증 정확도 (내부 측정값)</p>
        <h2>어디까지 맞고,<br>무엇이 아직 부족한지</h2>
        <p>측정된 값만 적었습니다. 남은 과제 8가지는 이 숫자를 끌어올리는 작업입니다.</p>
      </div>

      <div class="pg-card">
        <div class="pg-bars">
          <div>
            <p class="pg-bar__top"><span>공종 일치<em>AI 이표기 매칭 후(V11)</em></span><b>93.7%</b></p>
            <div class="pg-bar__track"><i style="width:93.7%"></i></div>
          </div>
          <div>
            <p class="pg-bar__top is-low"><span>품명·규격·단위 일치<em>8-1단계 재검증 963행</em></span><b>38.4%</b></p>
            <div class="pg-bar__track"><i style="width:38.4%"></i></div>
          </div>
          <div>
            <p class="pg-bar__top is-low"><span>단가 DB 정확도<em>실전 검증 전</em></span><b>40%</b></p>
            <div class="pg-bar__track"><i style="width:40%"></i></div>
          </div>
          <div>
            <p class="pg-bar__top is-low"><span>도면·한글 OCR 판독<em>실전 검증 전</em></span><b>35%</b></p>
            <div class="pg-bar__track"><i style="width:35%"></i></div>
          </div>
        </div>
        <p class="pg-callout">
          <b>해석</b> — 공종 단위 매칭은 93.7%까지 올라왔지만, 실제 단가 대조(40%)와 도면 판독(35%)은 아직 낮습니다.
          보유 내역서 8곳은 자체 현장 중심이라, 타사 견적서·도면으로 실전 검증을 거쳐야 유료 판매가 가능합니다.
        </p>
      </div>

      <ul class="pg-count" style="margin-top:22px">
        <li><b>1,862행</b><span>확보 세부 공종(현장 8곳)</span></li>
        <li><b>57종</b><span>자재 시세(유통 30 · 소매 27)</span></li>
        <li><b>963행</b><span>재검증 대상</span></li>
      </ul>
    </div>
  </section>

'''

TODO = '''  <!-- ============ 4. 남은 과제 ============ -->
  <section class="section" id="todo">
    <div class="wrap">
      <div class="section-head">
        <p class="eyebrow">4. 남은 과제</p>
        <h2>상용화 전에 남은 여덟 가지</h2>
        <p>우선순위 최상 6가지와 상 2가지입니다. 이 여덟 가지를 10~14단계 로드맵으로 묶어 진행합니다.</p>
      </div>

      <div class="pg-stages">

        <article class="pg-stage is-next">
          <div class="pg-stage__head">
            <span class="pg-stage__no">과제 1~6 · 우선순위 최상</span>
            <span class="badge">상용화 전 필수</span>
          </div>
          <h3>데이터·정확도·시스템</h3>
          <ul class="case__points">
            <li><b>표준품셈·물가정보·시장단가 실제 연동</b> — 유통물가는 자동 수집이 금지되어 있어 상업 이용 사전 협의가 필요합니다.</li>
            <li><b>경제 상황에 따른 단가 자동 업데이트</b></li>
            <li><b>AI 견적·도면(한글 OCR) 검증 정확도 실전 검증</b> — 현재 단가 DB 40%, 도면 판독 35% 수준입니다.</li>
            <li><b>건축물 유형별 검증 자료 확대</b> — 현재 보유 내역서 8곳 중심입니다.</li>
            <li><b>대표 1인 운영 가능 여부(건당 처리시간) 실측</b></li>
            <li><b>실제 결제·서버 보안·개인정보 보호 시스템 구축</b> — 접수 시스템 V20은 로컬 시험용입니다.</li>
          </ul>
        </article>

        <article class="pg-stage is-next">
          <div class="pg-stage__head">
            <span class="pg-stage__no">과제 7~8 · 우선순위 상</span>
            <span class="badge">판매 전 정리</span>
          </div>
          <h3>약관·책임 기준과 유료 판매시험</h3>
          <ul class="case__points">
            <li><b>이용약관·검증 책임·환불 기준 확정</b> — 검증 결과의 한계와 책임 범위를 문서로 정합니다.</li>
            <li><b>실제 고객 대상 유료 판매시험</b> — 확정 가격으로 몇 건을 받아 처리시간과 만족도를 확인합니다.</li>
          </ul>
        </article>

        <article class="pg-stage is-next">
          <div class="pg-stage__head">
            <span class="pg-stage__no">향후 로드맵</span>
            <span class="badge">10~14단계</span>
          </div>
          <h3>10단계 → 14단계</h3>
          <ul class="pg-chips">
            <li>10단계 · 단가 데이터 고도화</li>
            <li>11단계 · AI 자동검증 엔진</li>
            <li>12단계 · 실제 현장 정확도 검증</li>
            <li>13단계 · 시스템 안정화·보안</li>
            <li>14단계 · 실전 운영·사업성 검증</li>
          </ul>
        </article>

      </div>

      <p class="pg-foot">
        기준 시각 2026-12-27 · 다음 갱신은 남은 과제 진행 결과가 나온 시점입니다.
      </p>
    </div>
  </section>

'''


def repl(text, start, end, new):
    i = text.index(start)
    j = text.index(end, i + len(start))
    return text[:i] + new + text[j:]


src = repl(src, '  <section class="std-hero">', '  <!-- ============ 1. 전체 요약 ============ -->', HERO)
src = repl(src, '  <!-- ============ 1. 전체 요약 ============ -->', '  <!-- ============ 2. 단계별 진행 내역 ============ -->', SUMMARY)
src = repl(src, '  <!-- ============ 2. 단계별 진행 내역 ============ -->', '  <!-- ============ 3. 공종별 커버리지 ============ -->', STAGES)
src = repl(src, '  <!-- ============ 3. 공종별 커버리지 ============ -->', '  <!-- ============ 4. 남은 과제 ============ -->', COVERAGE)
src = repl(src, '  <!-- ============ 4. 남은 과제 ============ -->', '</main>', TODO)

src = src.replace('assets/style.css?v=20261217b', 'assets/style.css?v=20261217c')

io.open(P, "w", encoding="utf-8").write(src)
print("ok", len(src))
