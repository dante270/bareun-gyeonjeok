/* =========================================================
   바른건축견적연구소 랜딩페이지 — app.js
   계산기 · 신청서 · 샘플 확대 · 복사/메일/DM
   ========================================================= */

/* ---------------------------------------------------------
   ▼▼▼ 설정 (여기만 고치면 됩니다) ▼▼▼
   자동 접수를 켜려면 SUBMIT_WEBHOOK_URL 에 주소를 넣으세요.
   - Google Apps Script 웹앱(doPost) / Formspree / Zapier / Make 등
     JSON(POST)을 받아 주는 곳이면 그대로 동작합니다.
   - 비워 두면 웹훅 전송을 건너뛰고, 아래 '요약 복사 · 메일 · 인스타 DM'
     방식만 사용합니다 (지금 상태).
   --------------------------------------------------------- */
const CONFIG = {
  // Google Apps Script 웹앱(doPost) — 바른건축견적연구소_진단신청 시트 기록 + 메일 알림
  SUBMIT_WEBHOOK_URL: 'https://script.google.com/macros/s/AKfycby6FBWBlDX7QExabFnMtuNjZw3ZartTkLpxorGsSXiMcinkeZV7MkabncgudavWmncw/exec',
  // 최근 접수·검토 현황을 구글 시트 등에서 JSON(배열)으로 받아올 주소.
  // 비워 두면 아래 RECENT_REQUESTS에 직접 적은 '실제 확인 건'만 표시합니다.
  RECENT_REQUESTS_URL: '',
  CONTACT_EMAIL: 'bonne.soft@gmail.com',
  INSTAGRAM: 'bareun_gyeonjeok',
};

/* ---------------------------------------------------------
   최근 접수 · 검토 현황 (허위 실시간 데이터 금지)
   - 실제로 접수·확인했거나 검토·대조한 익명 건만 적습니다.
     (상호·지번·실명 제외, 지역은 시·도(구) 단위까지만)
   - status: 'done'(검토 완료) · 'checking'(단가 대조중) · 'received'(접수 확인)
   - 추후 구글 시트 웹훅을 연결할 때는 CONFIG.RECENT_REQUESTS_URL 에 JSON 배열 주소를 넣으면
     같은 형식의 항목으로 이 목록이 자동으로 바뀝니다.
   --------------------------------------------------------- */
const RECENT_REQUESTS = [
  {
    status: 'checking',
    place: '부산 도심 · 근생 지붕·외장 공사',
    summary:
      '단종된 자재의 동등 이상 대체 자재를 찾고, 대체안별 발주 단가가 현 시세에 맞는지 <em>단가 대조 중</em>입니다.',
    tags: ['자재 대안', '단가 대조'],
  },
  {
    status: 'done',
    place: '부산 사상구 · 공장 신축',
    summary:
      '내역서 2부 상호 대조 — H빔 자재·가공 단가를 12월 유통 시세(원/kg)와 대조하고, 처마홈통 단가 <em>약 2.5배</em> 차이를 확인해 항목별 조정안을 정리했습니다.',
    tags: ['단가 대조', '시세 대조'],
  },
  {
    status: 'done',
    place: '경북 경주 · 근린생활시설 신축',
    summary:
      '내역서 1부 대조 — 잡석지정·다짐 항목 단가가 통상의 <em>약 10분의 1</em>로 기재된 것을 찾아 약 254만 원 과소 계상으로 정리하고, 누락 공종을 함께 표시했습니다.',
    tags: ['단가 오기', '누락 공종'],
  },
  {
    status: 'done',
    place: '130평 · 특수창고·사육시설 신축',
    summary:
      '공법·예산 최적화 — 일반 H빔 대신 아연각관·파이프 트러스 경량골조로 바꿔 예산 1억 3,000만 원(VAT 별도) 개산 견적을 확정했습니다.',
    tags: ['공법 최적화', '예산 맞춤'],
  },
];

const REQUEST_STATUS = {
  done: '검토 완료',
  checking: '단가 대조중',
  received: '접수 확인',
};

/* ---------------------------------------------------------
   공사 유형별 평당 개산 단가 (원/평, VAT 별도)
   근거: 2026년 12월 기준(시중노임 2026.9.1, 자재 2026.12) 및 표준단가 DB,
        실제 접수 견적 사례를 평당으로 환산한 참고 범위
   --------------------------------------------------------- */
const TYPES = {
  warehouse: {
    label: '경량철골 창고',
    min: 2_300_000,
    max: 3_000_000,
    scale: true,
    basis: '철골·판넬·바닥 콘크리트·창호·기본 전기 포함 기준',
    cases: '참고 사례 — 일반 경량철골 창고 117평 계획 예산 3억 1,200만 원(평당 약 267만 원). 하우스형 아연각관 골조 사례는 별도 사양입니다',
  },
  factory: {
    label: '철골조 공장',
    min: 2_700_000,
    max: 3_500_000,
    scale: true,
    basis: 'H빔 골조·판넬·바닥·창호·소방 포함 기준 (내화도장은 면적·층수 요건에 따라 포함/별도)',
    cases: '참고 사례 — 덕포동 96평 공장 2억 8,200만 원(창호·소방 제외, 평당 약 294만 원)',
  },
  commercial: {
    label: '철골조 근생(상가)',
    min: 4_200_000,
    max: 6_000_000,
    scale: true,
    basis: '마감·설비 포함 2층 규모 기준',
    cases: '용도·층수·마감 등급에 따라 차이가 가장 큰 유형입니다',
  },
  rc_commercial: {
    label: 'RC조 근생·상가 신축',
    min: 6_300_000,
    max: 8_400_000,
    scale: true,
    basis: '철근콘크리트 골조·마감·설비 포함, 지하층·승강기 제외 기준',
    cases: '지하층은 평당 70만~120만 원, 승강기는 1기당 6,000만~9,000만 원이 더해지는 경우가 많습니다',
  },
  rc_house: {
    label: 'RC조 단독·전원주택',
    min: 6_800_000,
    max: 9_200_000,
    scale: true,
    basis: '철근콘크리트 골조·외장·창호·기본 설비 포함, 조경·부지 정지 제외 기준',
    cases: '지붕 형태와 마감 등급, 지하층 유무에 따라 차이가 크게 나는 유형입니다',
  },
  wood_house: {
    label: '경량목구조 단독·전원주택',
    min: 6_000_000,
    max: 8_500_000,
    scale: true,
    basis: '경량목구조 골조·단열·외장·창호·기본 설비 포함 기준',
    cases: '2층·데크·조경 포함 여부, 목재 등급에 따라 달라집니다',
  },
  reno: {
    label: '주거 올수리',
    min: 1_000_000,
    max: 1_900_000,
    scale: false,
    basis: '철거·설비 교체·마감·도배 포함 기준',
    cases: '참고 단가 — 24평 표준 올수리 약 2,345만 원 (평당 약 98만 원)',
  },
  interior: {
    label: '상가·사무실 인테리어',
    min: 1_200_000,
    max: 2_600_000,
    scale: false,
    basis: '철거·전기·조명·바닥·도장 등 마감 공사 기준',
    cases: '화장실·주방 신설, 간판·집기·냉난방 설비는 별도입니다',
  },
  remodel: {
    label: '리모델링·대수선·증축',
    min: 2_100_000,
    max: 3_900_000,
    scale: true,
    basis: '구조 보강·철거·마감·설비 갱신 포함 기준',
    cases: '내력벽 철거와 구조 보강 범위, 증축 면적에 따라 크게 달라집니다',
  },
  demolish_interior: {
    label: '실내철거 (인테리어·원상복구)',
    min: 100_000,
    max: 250_000,
    scale: false,
    basis: '상가·사무실 내부 마감·집기 철거와 반출·폐기물 처리 포함 기준',
    cases: '폐기물량, 층수와 양중(엘리베이터 유무) 여건에 따라 달라집니다',
  },
  demolish_small: {
    label: '멸실철거·해체신고 대상',
    min: 180_000,
    max: 350_000,
    scale: false,
    basis: '가설울타리·폐기물 처리·장비 반입 포함 기준 (연면적 500㎡·높이 12m·3개층 이하 등 소규모)',
    cases: '해체신고 대상 소규모 건축물 기준이며, 지하 구조물·기초 철거는 별도입니다',
  },
  demolish_big: {
    label: '멸실철거·해체허가 대상',
    min: 300_000,
    max: 520_000,
    scale: false,
    basis: '해체계획서 심의·가설비계 반영 기준, 해체감리비 별도 (해체허가 대상 대규모)',
    cases: '해체감리비는 건축주 직접계약으로 별도이며, 상주·비상주 지정에 따라 금액이 달라집니다',
  },
};

/* ---------- 원화 표기 ---------- */
const UNIT = 100_000; // 10만 원 단위 반올림

function fmtWon(n) {
  if (!isFinite(n) || n <= 0) return '—';
  let v = Math.round(n / UNIT) * UNIT;
  let eok = Math.floor(v / 1e8);
  let man = Math.round((v % 1e8) / 1e4);
  if (man >= 10000) {
    eok += 1;
    man -= 10000;
  }
  const manStr = man.toLocaleString('ko-KR');
  if (eok > 0 && man > 0) return `${eok}억 ${manStr}만 원`;
  if (eok > 0) return `${eok}억 원`;
  return `${manStr}만 원`;
}

function fmtMan(n) {
  return Math.round(n / 1e4).toLocaleString('ko-KR');
}

/* ---------- 규모 보정 (클수록 평당 단가 완만히 하락) ---------- */
function areaFactor(pyeong) {
  const p = Number(pyeong) || 0;
  if (p <= 0) return 1;
  const f = p <= 100 ? 1 + (100 - p) * 0.0012 : 1 - Math.min(0.22, (p - 100) * 0.00075);
  return Math.min(1.15, Math.max(0.78, f));
}

/* =========================================================
   계산기
   ========================================================= */
const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => Array.from(document.querySelectorAll(sel));

const areaInput = $('#areaInput');
const areaRange = $('#areaRange');
const resultType = $('#resultType');
const resultRange = $('#resultRange');
const resultPerPy = $('#resultPerPy');
const resultBasisLine = $('#resultBasisLine');
const resultCaseLine = $('#resultCaseLine');

let lastCalc = null;

function currentTypeKey() {
  const el = document.querySelector('input[name="ctype"]:checked');
  return el ? el.value : 'warehouse';
}

function clampArea(v) {
  const n = Math.round(Number(v));
  if (!isFinite(n) || n <= 0) return null;
  return Math.min(1000, Math.max(1, n));
}

function paintRange() {
  const min = Number(areaRange.min);
  const max = Number(areaRange.max);
  const val = Number(areaRange.value);
  const pct = ((val - min) / (max - min)) * 100;
  areaRange.style.setProperty('--p', pct + '%');
}

function updateCalc() {
  const key = currentTypeKey();
  const t = TYPES[key];
  const area = clampArea(areaInput.value);

  if (!area) {
    resultType.textContent = `${t.label} · 평수를 입력해 주세요`;
    resultRange.innerHTML = '—';
    resultPerPy.textContent = '평수를 입력하면 범위가 계산됩니다';
    resultBasisLine.textContent = t.basis;
    resultCaseLine.textContent = t.cases;
    lastCalc = null;
    return;
  }

  const f = t.scale ? areaFactor(area) : 1;
  const low = area * t.min * f;
  const high = area * t.max * f;

  resultType.textContent = `${t.label} · ${area.toLocaleString('ko-KR')}평`;
  resultRange.innerHTML = `${fmtWon(low)} <span class="tilde">~</span> ${fmtWon(high)}`;
  resultPerPy.textContent =
    `평당 ${fmtMan(t.min * f)}만 ~ ${fmtMan(t.max * f)}만 원 · VAT 별도`;
  resultBasisLine.textContent = t.basis;
  resultCaseLine.textContent = t.cases;

  lastCalc = {
    key,
    label: t.label,
    area,
    low,
    high,
    perPyMin: t.min * f,
    perPyMax: t.max * f,
  };

  // 슬라이더 위치 동기화
  const sliderVal = Math.min(Number(areaRange.max), Math.max(Number(areaRange.min), area));
  if (Number(areaRange.value) !== sliderVal) {
    areaRange.value = sliderVal;
    paintRange();
  }

  // 빠른 선택 칩 활성 표시 (색은 style.css의 .chip.is-on)
  $$('#areaChips .chip').forEach((c) => {
    const on = Number(c.dataset.area) === area;
    c.classList.toggle('is-on', on);
  });
}

if (areaInput && areaRange) {
  areaInput.addEventListener('input', updateCalc);
  areaInput.addEventListener('blur', () => {
    const a = clampArea(areaInput.value);
    areaInput.value = a ? a : '';
    updateCalc();
  });
  areaRange.addEventListener('input', () => {
    areaInput.value = areaRange.value;
    paintRange();
    updateCalc();
  });
  $$('input[name="ctype"]').forEach((r) => r.addEventListener('change', updateCalc));
  $$('#areaChips .chip').forEach((c) =>
    c.addEventListener('click', () => {
      areaInput.value = c.dataset.area;
      paintRange();
      updateCalc();
    })
  );
  paintRange();
  updateCalc();
}

/* =========================================================
   신청서
   ========================================================= */
const form = $('#applyForm');
const receipt = $('#receipt');
const receiptText = $('#receiptText');
const receiptNote = $('#receiptNote');
const formError = $('#formError');
const btnMail = $('#btnMail');
const btnDm = $('#btnDm');
const btnCopy = $('#btnCopy');
const btnAgain = $('#btnAgain');
const fType = $('#fType');
const fMemo = $('#fMemo');
const fScale = $('#fScale');
const scaleHint = $('#scaleHint');
const fDocsNone = $('#fDocsNone');

/* 예상 공사 규모 구간 — option value 와 반드시 같아야 합니다 */
const SCALE_SMALL = '3,000만 원 미만 (간이 계산기 참고 권장)';
const SCALE_1 = '3,000만 원 ~ 1억 원';
const SCALE_2 = '1억 원 ~ 3억 원';
const SCALE_3 = '3억 원 이상';

/* 선택한 보유 자료 */
function pickedDocs() {
  return $$('input[name="docs"]:checked').map((el) => el.value);
}

/* 3,000만 원 미만을 고르면 간이 계산기 안내를 보여줌 */
function syncScaleHint() {
  if (!fScale || !scaleHint) return;
  scaleHint.hidden = fScale.value !== SCALE_SMALL;
}

if (fScale) fScale.addEventListener('change', syncScaleHint);

/* '견적서·도면 모두 없음'은 나머지와 같이 고를 수 없음 */
$$('input[name="docs"]').forEach((box) => {
  box.addEventListener('change', () => {
    if (!box.checked) return;
    if (box === fDocsNone) {
      $$('input[name="docs"]').forEach((other) => {
        if (other !== fDocsNone) other.checked = false;
      });
    } else if (fDocsNone) {
      fDocsNone.checked = false;
    }
  });
});

let lastSummary = '';

function todayKR() {
  const d = new Date(Date.now() + 9 * 3600 * 1000);
  const y = d.getUTCFullYear();
  const m = String(d.getUTCMonth() + 1).padStart(2, '0');
  const day = String(d.getUTCDate()).padStart(2, '0');
  return `${y}-${m}-${day}`;
}

function normalizePhone(v) {
  return String(v || '').replace(/[^0-9]/g, '');
}

function showError(msg) {
  formError.textContent = msg;
  formError.classList.add('is-on');
  formError.scrollIntoView({ behavior: 'smooth', block: 'center' });
}

function clearError() {
  formError.classList.remove('is-on');
  formError.textContent = '';
}

function buildSummary(data, withNote) {
  const lines = [
    `[바른건축견적연구소] ${data.service || '무료 1차 경고등 진단'}`,
    '',
    `· 이름/별칭 : ${data.name}`,
    `· 연락처 : ${data.phone}`,
    `· 현장 지역 : ${data.site || '-'}`,
    `· 공사 종류 : ${data.ctype}`,
    `· 예상 공사 규모 : ${data.scale || '-'}`,
    `· 보유 자료 : ${data.docs && data.docs.length ? data.docs.join(' / ') : '-'}`,
    `· 받은 견적 총액 : ${data.amount || '아직 받기 전'}`,
    `· 메모 : ${data.memo || '-'}`,
    `· 신청일 : ${todayKR()}`,
  ];
  if (withNote) {
    lines.push(
      '',
      '* 받으신 견적서 사진 또는 PDF를 함께 보내주세요.',
      '  업체명·개인정보는 가리셔도 진단에 문제 없습니다.'
    );
  }
  return lines.join('\n');
}

if (form) {
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    clearError();

    const data = {
      name: $('#fName').value.trim(),
      phone: $('#fPhone').value.trim(),
      site: $('#fArea').value.trim(),
      ctype: fType.value,
      scale: fScale ? fScale.value : '',
      docs: pickedDocs(),
      amount: $('#fAmount').value.trim(),
      service: document.getElementById('reviewKind')?.value || '무료 1차 경고등 진단',
      memo: fMemo.value.trim(),
    };
    const phoneDigits = normalizePhone(data.phone);
    const consent = $('#fConsent').checked;

    if (!data.name) return showError('이름 또는 별칭을 적어 주세요.');
    if (phoneDigits.length < 9 || phoneDigits.length > 11)
      return showError('연락처를 정확히 적어 주세요. (예: 010-0000-0000)');
    if (!data.ctype) return showError('공사 종류를 선택해 주세요.');
    if (!data.scale) return showError('예상 공사 규모를 선택해 주세요. (3,000만 원 미만은 간이 계산기로 먼저 가늠해 보세요)');
    if (!data.docs.length)
      return showError('보유 자료를 하나 이상 선택해 주세요. 견적서·도면이 모두 없으시면 마지막 항목을 골라 주세요.');
    if (!consent)
      return showError('입력하신 내용의 수집·이용에 동의해 주세요. (진단 회신 목적으로만 사용합니다)');

    lastSummary = buildSummary(data, false);

    // 자동 접수(웹훅) — 주소가 설정된 경우에만 전송
    let autoSent = false;
    if (CONFIG.SUBMIT_WEBHOOK_URL) {
      try {
        const res = await fetch(CONFIG.SUBMIT_WEBHOOK_URL, {
          method: 'POST',
          // Apps Script 웹앱은 JSON Content-Type의 CORS 사전요청(OPTIONS)에 응답하지 않습니다.
          // 사전요청이 생기지 않는 text/plain으로 보내고, 본문은 JSON 문자열 그대로 전달합니다.
          headers: { 'Content-Type': 'text/plain;charset=utf-8' },
          body: JSON.stringify({ ...data, page: location.href, sent_at: new Date().toISOString(), source: 'bareun-landing' }),
          redirect: 'follow',
        });
        autoSent = res.ok;
      } catch (err) {
        autoSent = false;
      }
    }

    receiptText.textContent = lastSummary;
    const lead = receipt.querySelector('.lead');
    if (lead) lead.textContent = autoSent
      ? '신청 내용이 접수됐습니다. 이제 카카오톡으로 견적서를 보내 주세요.'
      : '신청서가 아직 전송되지 않았습니다. 아래 카톡 버튼으로 견적서와 함께 보내 주세요.';

    const subject = `[바른건축견적연구소] ${data.service} — ${data.name} / ${data.ctype}`;
    btnMail.href =
      `mailto:${CONFIG.CONTACT_EMAIL}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(buildSummary(data, true))}`;
    btnDm.href = `https://ig.me/m/${CONFIG.INSTAGRAM}`;

    receiptNote.innerHTML = autoSent
      ? '<b>신청 내용은 접수되었습니다.</b> 받으신 견적서 사진·PDF를 카카오톡 채널 대화창에 보내주시면 바로 진단을 시작합니다. '
        + '메일(<a href="mailto:bonne.soft@gmail.com">bonne.soft@gmail.com</a>)로 보내셔도 됩니다. '
        + '업체명·대표자·연락처는 가리셔도 됩니다.'
      : '<b>[카톡으로 견적서 보내기]</b>를 눌러 채널 대화창에 <b>받으신 견적서 사진이나 PDF</b>를 보내 주세요. '
        + '[요약 복사]한 신청 내용을 함께 붙여넣으면 더 빠릅니다. '
        + '메일로 보내실 때는 <a href="mailto:bonne.soft@gmail.com">bonne.soft@gmail.com</a> 로 보내 주세요. '
        + '업체명·대표자·연락처는 가리셔도 진단에 문제 없습니다.';

    form.classList.add('is-off');
    receipt.classList.add('is-on');
    receipt.scrollIntoView({ behavior: 'smooth', block: 'center' });
  });
}

if (btnAgain) {
  btnAgain.addEventListener('click', () => {
    receipt.classList.remove('is-on');
    form.classList.remove('is-off');
    form.scrollIntoView({ behavior: 'smooth', block: 'center' });
  });
}

/* ---------- 복사 ---------- */
async function copyText(text) {
  try {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(text);
      return true;
    }
  } catch (err) {
    /* fallback */
  }
  try {
    const ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.position = 'fixed';
    ta.style.top = '-1000px';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    const ok = document.execCommand('copy');
    document.body.removeChild(ta);
    return ok;
  } catch (err) {
    return false;
  }
}

if (btnCopy) {
  btnCopy.addEventListener('click', async () => {
    const ok = await copyText(lastSummary || receiptText.textContent);
    toast(ok ? '신청 내용을 복사했습니다. 카톡·메일에 붙여넣어 주세요.' : '복사가 안 됐습니다. 내용을 길게 눌러 직접 복사해 주세요.');
  });
}

/* 카톡으로 보내기 — 누르면 신청 요약을 먼저 복사해 두어 대화창에 붙여넣기만 하면 되게 */
const btnKakao = $('#btnKakao');
if (btnKakao) {
  btnKakao.addEventListener('click', async () => {
    const ok = await copyText(lastSummary || receiptText.textContent);
    if (ok) toast('신청 내용을 복사했습니다. 카톡 대화창에 붙여넣어 주세요.');
  });
}

/* ---------- 토스트 ---------- */
let toastTimer = null;
function toast(msg) {
  const el = $('#toast');
  if (!el) return;
  el.textContent = msg;
  el.classList.add('is-on');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove('is-on'), 2600);
}

/* =========================================================
   샘플 리포트 확대
   ========================================================= */
const modal = $('#sampleModal');
const thumb = $('#sampleThumb');
const modalClose = $('#modalClose');

function openModal() {
  if (!modal) return;
  modal.classList.add('is-on');
  document.body.classList.add('is-locked');
  if (modalClose) modalClose.focus();
}

function closeModal() {
  if (!modal) return;
  modal.classList.remove('is-on');
  document.body.classList.remove('is-locked');
  if (thumb) thumb.focus();
}

if (thumb) {
  thumb.addEventListener('click', openModal);
  thumb.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      openModal();
    }
  });
}
if (modalClose) modalClose.addEventListener('click', closeModal);
if (modal) {
  modal.addEventListener('click', (e) => {
    if (e.target === modal) closeModal();
  });
}
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape' && modal && modal.classList.contains('is-on')) closeModal();
});

/* =========================================================
   계산 결과 → 신청서로 전달
   ========================================================= */
const calcToForm = $('#calcToForm');
if (calcToForm) {
  calcToForm.addEventListener('click', () => {
    if (!lastCalc) return;
    const optMatch = Array.from(fType.options).find((o) => o.value === lastCalc.label);
    if (optMatch && !fType.value) fType.value = lastCalc.label;

    // 계산 결과를 예상 공사 규모 구간으로도 넘겨 줌
    if (fScale) {
      const mid = (lastCalc.low + lastCalc.high) / 2;
      fScale.value =
        mid < 3e7 ? SCALE_SMALL
        : mid < 1e8 ? SCALE_1
        : mid < 3e8 ? SCALE_2
        : SCALE_3;
      syncScaleHint();
    }

    const line =
      `[간이 계산 결과] ${lastCalc.label} ${lastCalc.area}평 → `
      + `${fmtWon(lastCalc.low)} ~ ${fmtWon(lastCalc.high)} `
      + `(평당 ${fmtMan(lastCalc.perPyMin)}만~${fmtMan(lastCalc.perPyMax)}만 원, VAT 별도)`;
    if (fMemo) {
      if (!fMemo.value.trim()) fMemo.value = line;
      else if (!fMemo.value.includes('[간이 계산 결과]')) fMemo.value = `${line}\n${fMemo.value}`;
    }
  });
}

/* =========================================================
   기준표(standards.html)에서 넘어온 조건 반영
   예) index.html?type=rc_house&area=150&region=busan#apply
   ========================================================= */
const REGION_TEXT = {
  metro: '서울·경기·인천',
  busan: '부산·울산·경남',
  daegu: '대구·경북·충청',
  honam: '호남·강원',
  jeju: '제주·도서',
};

(function applyIncomingCondition() {
  let qs;
  try {
    qs = new URLSearchParams(location.search);
  } catch (err) {
    return;
  }
  if (!qs.toString()) return;

  const typeKey = qs.get('type');
  const areaParam = Number(qs.get('area'));
  const regionKey = qs.get('region');

  // 1) 계산기 공사 종류
  if (typeKey && TYPES[typeKey]) {
    const radio = document.querySelector(`input[name="ctype"][value="${typeKey}"]`);
    if (radio) radio.checked = true;
  }

  // 2) 평수
  if (isFinite(areaParam) && areaParam > 0 && areaInput) {
    const a = clampArea(areaParam);
    if (a) areaInput.value = a;
  }

  // 3) 신청서 공사 종류·현장 지역 (비어 있을 때만)
  if (typeKey && TYPES[typeKey] && fType) {
    const label = TYPES[typeKey].label;
    const opt = Array.from(fType.options).find((o) => o.value === label);
    if (opt && !fType.value) fType.value = label;
  }
  const areaField = document.getElementById('fArea');
  if (regionKey && REGION_TEXT[regionKey] && areaField && !areaField.value.trim()) {
    areaField.value = REGION_TEXT[regionKey];
  }

  if (areaRange) {
    areaRange.value = Math.min(Number(areaRange.max), Math.max(Number(areaRange.min), Number(areaInput.value) || 1));
    paintRange();
  }
  updateCalc();
})();

/* =========================================================
   최근 접수 · 검토 현황 렌더링
   - RECENT_REQUESTS 배열을 그대로 그립니다. (허위 데이터 금지)
   - fromFeed=true 인 항목(외부 JSON)은 HTML을 해석하지 않고 텍스트로만 넣습니다.
   ========================================================= */
function renderRecentRequests(list, fromFeed) {
  const host = document.getElementById('recentRequests');
  if (!host) return;
  host.innerHTML = '';
  (list || []).forEach((raw) => {
    if (!raw) return;
    const status = REQUEST_STATUS[raw.status] ? raw.status : 'received';

    const li = document.createElement('li');
    li.className = 'rq';

    const top = document.createElement('div');
    top.className = 'rq__top';

    const badge = document.createElement('span');
    badge.className = `rq__status rq__status--${status}`;
    badge.textContent = raw.statusLabel || REQUEST_STATUS[status];
    top.appendChild(badge);

    const tagsWrap = document.createElement('span');
    tagsWrap.className = 'rq__tags';
    (Array.isArray(raw.tags) ? raw.tags : []).forEach((t) => {
      const tag = document.createElement('span');
      tag.className = 'tag';
      tag.textContent = t;
      tagsWrap.appendChild(tag);
    });
    top.appendChild(tagsWrap);

    const body = document.createElement('div');
    body.className = 'rq__body';

    const place = document.createElement('p');
    place.className = 'rq__place';
    place.textContent = raw.place || '';
    body.appendChild(place);

    const desc = document.createElement('p');
    desc.className = 'rq__desc';
    if (fromFeed) desc.textContent = raw.summary || '';
    else desc.innerHTML = raw.summary || '';
    body.appendChild(desc);

    li.appendChild(top);
    li.appendChild(body);
    host.appendChild(li);
  });
}

renderRecentRequests(RECENT_REQUESTS, false);

/* 구글 시트 등 외부 JSON 주소가 설정되면 그 목록으로 갱신 (실패 시 수기 목록 유지) */
if (CONFIG.RECENT_REQUESTS_URL) {
  fetch(CONFIG.RECENT_REQUESTS_URL)
    .then((r) => (r.ok ? r.json() : Promise.reject(new Error('feed ' + r.status))))
    .then((rows) => {
      if (Array.isArray(rows) && rows.length) renderRecentRequests(rows, true);
    })
    .catch(() => {});
}
(function setupReview(){
  const select=document.getElementById('reviewKind');
  if (!select) return;
  const info=document.getElementById('reviewInfo');
  const guidance=[
    '견적서 한 부를 보내 주세요. 평당가 위치(하·중·상)와 위험 신호 영역·개수(경고등)까지 A4 1장으로 정리해 드립니다. 항목별 차액·질문지·특약 문구는 유료 정밀 리포트에서 드립니다. (무료 · 현장당 1회)',
    '정밀 견적 + 특약 방어(1부 기준) — 30만 원(VAT 별도). 견적서 1부와 내역을 보내 주세요. 누락·과다 항목별 차액표, 시공사 협상 질문지, 추가비 차단 특약 문구, 계약서 독소조항 점검을 A4 1장으로 드립니다.',
    '2개사 비교 + 특약 방어 — 40만 원(VAT 별도). 같은 현장의 견적서 2부를 보내 주세요. 두 견적을 동일 기준으로 환산해 비교하고, 누락·과다 차액표·협상 질문지·추가비 차단 특약 문구·계약서 독소조항 점검까지 드립니다.',
    '시공 중 현장 기성 검수(1회) — 40만 원(VAT 별도 · 부울경 기준). 기성금 지급 전 현장을 방문해 자재·규격을 대조하고 지급 판정서를 드립니다. 타 지역 출장비는 별도입니다.',
    '시공 중 현장 기성 검수 3회 패키지(착공·골조·마감) — 100만 원(VAT 별도 · 부울경 기준). 회차별 현장 방문으로 자재·규격을 대조하고 지급 판정서를 드립니다. 타 지역 출장비는 별도입니다.',
    '하자·분쟁 기술 리포트 — 80만 원~(VAT 별도 · 별도 협의). 도면·시방서·현장 사진을 대조한 기술 쟁점서를 작성합니다. 법률 자문·감정평가는 대체하지 않으며, 범위는 별도 협의합니다.',
    '전체 물량 재산출·현장 실측처럼 범위가 큰 검토는 자료를 본 뒤 별도 견적으로 안내합니다. 먼저 무엇을 확인하고 싶은지 적어 주세요.'
  ];
  function update(){ info.textContent=guidance[select.selectedIndex] || guidance[0]; }
  select.addEventListener('change', update);
  update();
  document.querySelectorAll('a[href="#apply"]').forEach(link=>link.addEventListener('click',()=>{
    form.classList.remove('is-off');
    receipt.classList.remove('is-on');
    select.selectedIndex=Number(link.dataset.review || 0);
    update();
  }));
})();
