/* =========================================================
   바른건축견적연구소 — standards.js
   평당가 기준표: 권역 보정 · 유형 선택 · 등급별 총액
   ========================================================= */
(function () {
  'use strict';

  /* ---------- 권역 (index.html 일반 문구와 맞춰 둘 것) ---------- */
  var REGIONS = {
    metro: { name: '수도권', rate: '+8%', f: 1.08 },
    busan: { name: '부산·울산·경남', rate: '100%', f: 1.0 },
    daegu: { name: '대구·경북·충청', rate: '-3%', f: 0.97 },
    honam: { name: '호남·강원', rate: '-1%', f: 0.99 },
    jeju: { name: '제주·도서', rate: '+20%', f: 1.2 },
  };

  var state = { region: 'busan', area: 100 };

  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* ---------- 숫자 표기 ---------- */
  function roundTo(v) {
    if (v >= 500000) return Math.round(v / 10000) * 10000; // 50만 원 이상: 1만 원 단위
    if (v >= 50000) return Math.round(v / 1000) * 1000;    // 5만 원 이상: 1천 원 단위
    return Math.round(v / 100) * 100;
  }

  function fmtWon(v) {
    v = roundTo(v);
    if (v < 10000) return v.toLocaleString('ko-KR') + '원';
    var man = Math.floor(v / 10000);
    var rest = v % 10000;
    var manStr = man.toLocaleString('ko-KR');
    if (!rest) return manStr + '만 원';
    return manStr + '만 ' + rest.toLocaleString('ko-KR') + '원';
  }

  function fmtTotal(v) {
    v = Math.round(v / 10000) * 10000;
    if (!isFinite(v) || v <= 0) return '—';
    var eok = Math.floor(v / 1e8);
    var man = Math.round((v % 1e8) / 1e4);
    if (eok && man) return eok + '억 ' + man.toLocaleString('ko-KR') + '만 원';
    if (eok) return eok + '억 원';
    return man.toLocaleString('ko-KR') + '만 원';
  }

  function areaNow() {
    var el = $('#stdArea');
    if (!el) return state.area;
    var n = Math.round(Number(el.value));
    if (!isFinite(n) || n <= 0) return null;
    return Math.min(2000, Math.max(1, n));
  }

  /* ---------- 가격 반영 ---------- */
  function paintPrices() {
    var f = REGIONS[state.region].f;
    $$('[data-won]').forEach(function (el) {
      var base = Number(el.getAttribute('data-won'));
      if (!isFinite(base) || base <= 0) return;
      el.textContent = fmtWon(base * f);
    });
  }

  /* ---------- 등급별 총액 ---------- */
  function paintTotals() {
    var f = REGIONS[state.region].f;
    var area = areaNow();

    $$('.std-total').forEach(function (el) {
      var base = el.getAttribute('data-total');
      if (!base) return;
      var vals = base.split('|').map(Number);
      var head = '<b>총 예상 금액</b> ';
      if (!area) {
        el.innerHTML = head + '평수를 넣으면 등급별 총액을 보여드립니다.';
        return;
      }
      var rows = ['하', '중', '상'].map(function (g, i) {
        return g + ' <b>' + fmtTotal(vals[i] * f * area) + '</b>';
      });
      el.innerHTML = head + area.toLocaleString('ko-KR') + '평 · ' + rows.join(' / ') + ' <span class="std-total__vat">(VAT 별도)</span>';
    });
  }

  /* ---------- 같은 평수·다른 스펙 사례의 총액 ---------- */
  function paintSpecCases() {
    var f = REGIONS[state.region].f;
    $$('.spec-case').forEach(function (c) {
      var area = Number(c.getAttribute('data-area')) || 0;
      var ha = Number(c.getAttribute('data-ha'));
      var jung = Number(c.getAttribute('data-jung'));
      var sang = Number(c.getAttribute('data-sang'));
      if (!area) return;

      var set = function (sel, v) {
        var el = c.querySelector(sel);
        if (el) el.textContent = fmtTotal(v * f * area);
      };
      set('.js-ha', ha);
      set('.js-jung', jung);
      set('.js-sang', sang);
      set('.js-diff-mid', jung - ha);
      set('.js-diff-high', sang - ha);

      var areaEl = c.querySelector('.js-area');
      if (areaEl) areaEl.textContent = area.toLocaleString('ko-KR');
    });
  }

  /* ---------- 권역 라벨 ---------- */
  function paintRegionLabel() {
    var el = $('#regionLabelSum');
    if (!el) return;
    var r = REGIONS[state.region];
    el.textContent = r.name + ' ' + r.rate;
  }

  /* ---------- 권역 선택 ---------- */
  function setRegion(key) {
    if (!REGIONS[key]) return;
    state.region = key;

    $$('input[name="region"]').forEach(function (input) {
      input.checked = input.value === key;
    });
    $$('.region-note').forEach(function (note) {
      note.classList.toggle('is-on', note.getAttribute('data-region') === key);
    });

    paintPrices();
    paintTotals();
    paintSpecCases();
    paintRegionLabel();
    paintLinks();
  }

  $$('input[name="region"]').forEach(function (input) {
    input.addEventListener('change', function () {
      if (input.checked) setRegion(input.value);
    });
  });

  /* ---------- 유형 선택 ---------- */
  function setPanel(id, opts) {
    var target = document.getElementById(id);
    if (!target) return;

    $$('.std-panel').forEach(function (p) {
      p.classList.toggle('is-on', p === target);
    });
    $$('.std-chip').forEach(function (c) {
      var on = c.getAttribute('data-target') === id;
      c.classList.toggle('is-on', on);
      c.setAttribute('aria-pressed', on ? 'true' : 'false');
    });

    if (opts && opts.scroll && window.matchMedia('(max-width: 759px)').matches) {
      target.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }

  $$('.std-chip').forEach(function (chip) {
    chip.addEventListener('click', function () {
      setPanel(chip.getAttribute('data-target'), { scroll: true });
    });
  });

  /* ---------- 신청 링크에 조건 전달 ---------- */
  function paintLinks() {
    var area = areaNow();
    $$('.std-apply').forEach(function (a) {
      var key = a.getAttribute('data-key') || '';
      var q = new URLSearchParams();
      if (key) q.set('type', key);
      if (area) q.set('area', String(area));
      q.set('region', state.region);
      a.href = 'index.html?' + q.toString() + '#apply';
    });
  }

  /* ---------- 평수 입력 ---------- */
  var areaEl = $('#stdArea');
  if (areaEl) {
    areaEl.addEventListener('input', function () {
      paintTotals();
      paintLinks();
    });
    areaEl.addEventListener('blur', function () {
      var n = areaNow();
      if (n) areaEl.value = n;
    });
  }

  /* ---------- 초기화 ---------- */
  var checked = $('input[name="region"]:checked');
  var startRegion = checked ? checked.value : 'busan';

  // URL 에 region 이 있으면 그 권역으로 시작
  try {
    var qs = new URLSearchParams(location.search);
    var qRegion = qs.get('region');
    if (qRegion && REGIONS[qRegion]) startRegion = qRegion;
  } catch (e) { /* ignore */ }

  setRegion(startRegion);
  paintLinks();
})();
