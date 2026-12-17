#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
standards.html 생성 스크립트
- 평당가 상·중·하 / 지역 보정 데이터를 한 곳에 두고 정적 HTML을 만든다.
- 하 = 간이 계산기 최소값, 상 = 최대값, 중 = 중간값(1만 원 단위)으로 맞춰
  두 페이지의 숫자가 어긋나지 않게 한다.
- 실행: python3 tools/build_standards.py  (저장소 루트에서)
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "standards.html"
V_CSS = "20261217b"
V_JS = "20261217b"

# ---------------------------------------------------------------- 지역 보정
REGIONS = [
    {
        "key": "metro",
        "name": "수도권",
        "sub": "서울·경기·인천",
        "factor": 1.08,
        "rate": "+8%",
        "spread": "실무 형성 범위 +5~10%",
        "why": [
            "노임 단가가 지방보다 높고, 숙련 인력 확보에 경쟁이 붙습니다.",
            "소음·비산먼지·교통 통제 기준이 엄격해 장비 가동 시간이 짧고, 그만큼 공정이 늘어납니다.",
            "폐기물 반출·상차 비용과 자재 하역비가 높게 잡힙니다.",
        ],
        "watch": "경기 외곽·신도시는 지방과 비슷하게 나오기도 하고, 서울 도심·재개발 구역은 +10%를 넘는 경우도 있습니다.",
    },
    {
        "key": "busan",
        "name": "부산·울산·경남",
        "sub": "기준 지역",
        "factor": 1.00,
        "rate": "100%",
        "spread": "보정 없음 (이 표의 기준가)",
        "why": [
            "대형 건설·플랜트 인력 수요가 꾸준해 노임이 지방 평균보다 높은 편입니다.",
            "항만과 철강 단지가 가까워 철골·판넬·레미콘 조달이 유리합니다.",
            "이 페이지의 모든 평당가는 이 권역을 100%로 둔 값입니다.",
        ],
        "watch": "같은 권역 안에서도 울산 공단·부산 도심은 높게, 군·면 단위 현장은 낮게 형성됩니다.",
    },
    {
        "key": "daegu",
        "name": "대구·경북·충청",
        "sub": "내륙권",
        "factor": 0.97,
        "rate": "-3%",
        "spread": "실무 형성 범위 -5~0%",
        "why": [
            "인력 pool이 넉넉하고 부지 여유가 있어 가설·장비 비용이 낮게 잡힙니다.",
            "대구·경북은 철강·자재 유통이 가까워 자재비도 무난한 편입니다.",
        ],
        "watch": "충청 일부(천안·아산 등)는 수도권 자재·인력 영향을 받아 수도권에 가깝게 형성됩니다.",
    },
    {
        "key": "honam",
        "name": "호남·강원",
        "sub": "전라·광주·강원",
        "factor": 0.99,
        "rate": "-1%",
        "spread": "실무 형성 범위 -3~+5%",
        "why": [
            "인건비는 낮은 편이지만, 현장까지의 운송 거리와 장비 반입비가 붙습니다.",
            "호남 평야권은 낮게, 강원 산간·오지는 높게 벌어집니다.",
        ],
        "watch": "강원 산간·고지대는 적설·동절기 공정 지연과 장비 반입 난이도로 +5% 이상 붙는 경우가 있습니다.",
    },
    {
        "key": "jeju",
        "name": "제주·도서",
        "sub": "제주·섬 지역",
        "factor": 1.20,
        "rate": "+20%",
        "spread": "실무 형성 범위 +15~25%",
        "why": [
            "자재를 배로 들여야 해 운송비와 대기 기간이 함께 붙습니다.",
            "인력과 장비도 육지에서 들어오는 경우가 많아 숙박·체류비가 발생합니다.",
            "철거 폐기물을 외부로 반출하는 비용이 큽니다.",
        ],
        "watch": "섬 지역은 배편 일정에 공정이 묶여 대기 비용이 더해집니다. 소규모 공사일수록 할증 체감이 큽니다.",
    },
]

# ---------------------------------------------------------------- 공사 유형
# 하 / 상 = index.html 간이 계산기의 min / max 와 동일
GROUPS = [
    {
        "title": "신축 · 공장·창고",
        "types": [
            {
                "key": "warehouse",
                "label": "경량철골 창고",
                "unit": "연면적",
                "ha": 2_300_000, "jung": 2_600_000, "sang": 3_000_000,
                "img": ["types/type-01-warehouse.jpg"],
                "basis": "철골·판넬·바닥 콘크리트·창호·기본 전기 포함",
                "descs": [
                    "예산이 먼저일 때. 판넬·단창·기본 전기로 최소 사양만 맞춥니다.",
                    "실무에서 가장 많이 쓰는 선. 단열·복층창·홈통·방수까지 넣습니다.",
                    "징크·세라믹 외장에 시스템창호, 냉난방·소방까지 붙인 사양입니다.",
                ],
                "specs": [
                    ("단열·기밀", "50mm EPS 샌드위치판넬", "75~100mm 그라스울+판넬", "100~150mm 준불연+기밀 테이프"),
                    ("외장 마감", "도장 판넬(은회색)", "컬러강판 판넬, 부분 메탈", "징크·세라믹사이딩·메탈 패널"),
                    ("창호", "알루미늄 단창", "알루미늄 복층유리", "시스템창호(로이 복층유리)"),
                    ("설비·전기", "기본 배선, 형광등", "분전반 정리, LED 조명", "LED 배치 설계, 천장형 냉난방"),
                    ("바닥", "콘크리트 100mm·메쉬", "150mm·쇠흙손 마감", "200mm·에폭시 또는 하드너"),
                    ("포함 범위", "골조·판넬·창호·기본 전기", "+ 홈통·방수·출입 셔터", "+ 캐노피·소방·CCTV"),
                    ("별도 항목", "부지 정지·토목, 한전 인입", "인허가·감리", "조경·외부 공사"),
                ],
                "note": "경량철골 창고 117평 계획 예산이 평당 약 267만 원(예비비 포함)으로, 중 등급(260만 원) 안팎에 놓입니다. 130평 특수창고(아연각관·파이프 트러스 하우스형) 1억 3,000만 원 사례는 구조·사양이 다른 별도 기준입니다.",
            },
            {
                "key": "factory",
                "label": "철골조 공장",
                "unit": "연면적",
                "ha": 2_700_000, "jung": 3_000_000, "sang": 3_500_000,
                "img": ["types/type-02-factory.jpg"],
                "basis": "H빔 골조·판넬·바닥·창호·소방 포함 (내화도장은 면적·층수 요건에 따라 포함/별도)",
                "descs": [
                    "기본 H빔 골조에 판넬·간이 소방. 생산 설비가 단순한 공장에 맞습니다.",
                    "내화 피복과 스프링클러, 사무 파티션을 넣은 일반 공장 사양입니다.",
                    "대형 스팬·집진 설비·크레인까지 고려한 사양입니다.",
                ],
                "specs": [
                    ("골조", "H빔 기본 골조", "H빔+버팀보 보강", "대형 스팬 H빔+트러스"),
                    ("내화", "내화도장 1시간", "내화 뿜칠 피복", "뿜칠 피복+방청 코팅"),
                    ("판넬·단열", "75mm 판넬", "100mm 판넬", "100~150mm+우레탄 보강"),
                    ("바닥", "콘크리트 150mm", "200mm·쇠흙손 마감", "에폭시 코팅"),
                    ("설비", "기본 전기, 간이 소방", "스프링클러·옥내소화전", "대형 스팬·집진·오버헤드 크레인 포함"),
                    ("사무 공간", "없음(창고형)", "경량 파티션 사무실", "사무동 마감·냉난방"),
                    ("별도 항목", "부지 토목·인허가", "감리·설계 변경", "소방 설계 변경"),
                ],
                "note": "덕포동 96평 공장 2억 8,200만 원(창호·소방 제외) 실적은 평당 약 294만 원으로, 하 등급(270만 원) 기준선을 웃돌고 중 등급(300만 원) 아래에 놓입니다. 내화도장은 면적·층수 요건에 따라 포함·별도가 갈립니다.",
            },
        ],
    },
    {
        "title": "신축 · 근생·상가",
        "types": [
            {
                "key": "commercial",
                "label": "철골조 근생(상가)",
                "unit": "연면적",
                "ha": 4_200_000, "jung": 5_000_000, "sang": 6_000_000,
                "img": ["types/type-03-commercial.jpg"],
                "basis": "마감·설비 포함 2층 규모 기준",
                "descs": [
                    "판넬·스타코 마감에 기본 설비. 임대보다 직영 용도에 맞습니다.",
                    "1층 쇼윈도와 시스템에어컨 배관, 화장실을 갖춘 상가 사양입니다.",
                    "커튼월·석재 마감에 소방·주차 설비까지 넣은 사양입니다.",
                ],
                "specs": [
                    ("골조·층", "H빔 2층·데크 슬래브", "+ 합성보·층고 확보", "대형 스팬, 3층 이상"),
                    ("외장", "판넬+스타코 도장", "스타코+부분 타일", "징크·석재·복합판넬"),
                    ("창호", "알루미늄 이중창", "1층 쇼윈도 강화유리", "커튼월·시스템창호"),
                    ("설비", "기본 전기·급배수", "시스템에어컨 배관, 화장실 2개소", "소방·CCTV·주차 설비"),
                    ("내부 마감", "노출 콘크리트, 기본 마감", "바닥 타일·도장", "석재·수입 타일·조명 설계"),
                    ("별도 항목", "승강기, 간판, 집기", "테넌트 인테리어", "옥상 조경, 구조 보강"),
                ],
                "note": "용도·층수·마감 등급에 따라 차이가 가장 크게 나는 유형입니다. 임대 목적이면 테넌트 인테리어를 별도로 잡아야 합니다.",
            },
            {
                "key": "rc_commercial",
                "label": "RC조 근생·상가 신축",
                "unit": "연면적",
                "ha": 6_300_000, "jung": 7_200_000, "sang": 8_400_000,
                "img": ["types/type-04-rc-commercial.jpg"],
                "basis": "철근콘크리트 골조·마감·설비 포함, 지하층·승강기 제외",
                "descs": [
                    "스타코 외장과 기본 마감. 층별 임대보다 단일 용도에 맞습니다.",
                    "세라믹 타일 외장에 시스템창호 일부, 화장실·계단 마감을 갖춘 사양입니다.",
                    "석재·커튼월 외장에 전층 시스템창호, 호텔급 마감을 넣은 사양입니다.",
                ],
                "specs": [
                    ("골조", "RC 라멘조 기본", "+ 지하 일부·층고 확보", "대형 스팬, 지하 1~2층"),
                    ("외장", "스타코+도장", "세라믹 타일·고급 스타코", "석재·징크·커튼월"),
                    ("창호", "알루미늄 이중창", "시스템창호 일부", "전층 시스템창호(로이)"),
                    ("설비", "기본 위생·전기", "시스템에어컨 배관, 승강기 옵션", "중앙공조·소방·보안"),
                    ("내부 마감", "기본 마감", "화장실 타일, 화강석 계단", "호텔급 마감, 조명 설계"),
                    ("별도 항목", "지하층, 승강기", "테넌트 인테리어", "옥상 조경·부대시설"),
                ],
                "note": "지하층은 평당 70만~120만 원, 승강기는 1기당 6,000만~9,000만 원이 더해지는 경우가 많습니다.",
            },
        ],
    },
    {
        "title": "신축 · 단독·전원주택",
        "types": [
            {
                "key": "rc_house",
                "label": "RC조 단독·전원주택",
                "unit": "연면적",
                "ha": 6_800_000, "jung": 7_800_000, "sang": 9_200_000,
                "img": ["types/type-05-rc-house.jpg"],
                "basis": "골조·외장·창호·기본 설비 포함, 조경·부지 정지 제외",
                "descs": [
                    "스타코 외장, 이중창, 비닐 바닥. 구조와 생활 기능에 집중한 사양입니다.",
                    "부분 타일·시스템창호·강마루를 넣은, 요즘 가장 많이 짓는 사양입니다.",
                    "석재·징크 외장, 3중유리, 중앙공조와 빌트인까지 넣은 사양입니다.",
                ],
                "specs": [
                    ("단열·기밀", "100mm EPS", "120~150mm 준불연", "200mm+기밀·결로 방지"),
                    ("외장", "스타코·도장", "스타코+부분 타일", "석재·징크·세라믹사이딩"),
                    ("창호", "알루미늄 이중창", "시스템창호 일부", "3중유리 시스템창호"),
                    ("설비", "개별 보일러, 기본 위생", "시스템에어컨 1대, 환기", "중앙공조, 전열교환 환기"),
                    ("내부 마감", "비닐계 바닥, 기본 도배", "강마루·타일·실크", "원목마루, 수입 타일, 빌트인"),
                    ("별도 항목", "조경·부지 정지·데크", "가구·조명", "스마트홈·태양광"),
                ],
                "note": "지붕 형태, 마감 등급, 지하층 유무에 따라 차이가 크게 나는 유형입니다. 조경·부지 정지는 이 표에 들어 있지 않습니다.",
            },
            {
                "key": "wood_house",
                "label": "경량목구조 단독·전원주택",
                "unit": "연면적",
                "ha": 6_000_000, "jung": 7_000_000, "sang": 8_500_000,
                "img": ["types/type-06-wood-house.jpg"],
                "basis": "경량목구조 골조·단열·외장·창호·기본 설비 포함",
                "descs": [
                    "2×6 구조재에 그라스울 단열, 사이딩 외장. 기본 사양입니다.",
                    "단열 보강과 세라믹 사이딩, 시스템창호 일부를 넣은 사양입니다.",
                    "고급 구조재에 천연목·징크 외장, 3중유리와 환기 설비까지 넣습니다.",
                ],
                "specs": [
                    ("구조", "2×6 구조재", "2×6+구조 보강", "2×8·고급 구조재"),
                    ("단열·기밀", "120mm 그라스울", "150mm+방습", "180~200mm+기밀 테이프"),
                    ("외장", "비닐·섬유시멘트 사이딩", "세라믹 사이딩", "천연목·징크"),
                    ("창호", "알루미늄 이중창", "시스템창호 일부", "3중유리 시스템창호"),
                    ("설비", "기본 보일러·위생", "환기, 에어컨 1대", "전열교환 환기, 중앙 냉난방"),
                    ("내부 마감", "기본 도배·장판", "강마루·타일", "원목 마루, 주문제작 가구"),
                ],
                "note": "2층·데크·조경 포함 여부와 목재 등급에 따라 달라집니다. 목구조는 방수·기밀 시공 품질이 하자로 이어지기 쉬운 부분입니다.",
            },
        ],
    },
    {
        "title": "인테리어 · 리모델링",
        "types": [
            {
                "key": "reno",
                "label": "주거 올수리",
                "unit": "전용면적",
                "ha": 1_000_000, "jung": 1_400_000, "sang": 1_900_000,
                "img": ["types/type-07-reno.jpg"],
                "basis": "철거·설비 교체·마감·도배 포함",
                "descs": [
                    "부분 철거에 장판·실크, 싱크대·도기 교체 수준입니다.",
                    "전체 철거와 폐기물 반출, 강마루·욕실 타일, 도어 교체를 넣습니다.",
                    "구조 손봄과 원목마루, 주문제작 가구, 배관 전면 교체까지 넣습니다.",
                ],
                "specs": [
                    ("철거", "부분 철거", "전체 철거·폐기물 반출", "전체 철거+구조 손봄"),
                    ("바닥·벽", "장판·실크 도배", "강마루·실크·부분 타일", "원목마루, 수입 벽지·도장"),
                    ("주방·욕실", "싱크대·도기 교체", "시스템 싱크대, 욕실 타일", "주문제작 가구, 수입 타일"),
                    ("설비", "부분 보수", "분전반·도어 교체", "배관·배선 전면 교체, 환기"),
                    ("조명", "LED 교체", "매립등·간접조명 일부", "조명 설계"),
                ],
                "note": "24평 표준 올수리 약 2,345만 원 사례는 평당 약 98만 원으로, 하 등급(100만 원) 기준선에 가까운 2025년 이전 사례입니다. 아파트는 관리사무소 반입 규정과 엘리베이터 보양이 공정을 좌우합니다.",
            },
            {
                "key": "interior",
                "label": "상가·사무실 인테리어",
                "unit": "전용면적",
                "ha": 1_200_000, "jung": 1_900_000, "sang": 2_600_000,
                "img": ["types/type-08-interior.jpg"],
                "basis": "철거·전기·조명·바닥·도장 등 마감 공사 기준",
                "descs": [
                    "철거·도장·비닐 바닥·직부등. 개업 일정이 급할 때 쓰는 사양입니다.",
                    "경량철골 천장, 매립등, 시스템에어컨, 화장실 1개소를 넣은 사양입니다.",
                    "수입 마감재, 조명 설계, 주문제작 가구, 방음·환기까지 넣은 사양입니다.",
                ],
                "specs": [
                    ("철거·반출", "마감 철거·반출", "전체 철거·분리배출", "철거+보양·야간 작업"),
                    ("천장·벽", "도장·합판", "경량철골+석고·도장", "수입 마감재, 간접조명"),
                    ("바닥", "비닐·합판", "강마루·타일", "원목·석재 타일"),
                    ("설비", "기본 배선", "전기 증설, 시스템에어컨", "냉난방·환기·방음"),
                    ("가구·조명", "기성 집기", "일부 맞춤 가구", "주문제작 가구, 조명 설계"),
                ],
                "note": "화장실·주방 신설, 간판, 집기, 냉난방 설비는 이 표에 들어 있지 않습니다. 상가는 층별 소방·전기 증설 여부를 먼저 확인해야 합니다.",
            },
            {
                "key": "remodel",
                "label": "리모델링·대수선·증축",
                "unit": "연면적",
                "ha": 2_100_000, "jung": 2_900_000, "sang": 3_900_000,
                "img": ["types/type-09-remodel.jpg"],
                "basis": "구조 보강·철거·마감·설비 갱신 포함",
                "descs": [
                    "마감 위주. 구조는 건드리지 않고 설비도 기존 것을 씁니다.",
                    "내력벽 일부 보강, 설비 갱신, 창호 전면 교체, 방수까지 넣습니다.",
                    "구조 보강 설계와 전면 철거, 외장 교체·증축까지 포함합니다.",
                ],
                "specs": [
                    ("구조", "마감 위주", "내력벽 일부 보강·철거", "구조 보강 설계, 전면 철거"),
                    ("단열·외장", "기존 유지", "단열 보강, 부분 외장", "단열·기밀 보강, 외장 교체"),
                    ("창호", "부분 교체", "전면 교체", "시스템창호 전면"),
                    ("설비", "기존 활용", "설비 갱신", "전기·설비 전면 교체"),
                    ("인허가", "실내 공사", "대수선 신고", "구조안전 확인, 증축 허가"),
                ],
                "note": "내력벽 철거와 구조 보강 범위, 증축 면적에 따라 크게 달라집니다. 구조 변경이 들어가면 구조계산서와 대수선 허가가 먼저입니다.",
            },
        ],
    },
    {
        "title": "철거",
        "types": [
            {
                "key": "demolish_interior",
                "label": "실내철거 (인테리어·원상복구)",
                "unit": "전용면적",
                "ha": 100_000, "jung": 175_000, "sang": 250_000,
                "img": ["types/type-10-demolish-interior.jpg"],
                "basis": "실내 마감·집기 철거와 반출·폐기물 처리 포함",
                "descs": [
                    "마감재·집기만 철거하고 일반 폐기물로 반출합니다.",
                    "바닥·천장·설비까지 철거하고 분리배출·처리 증빙을 남깁니다.",
                    "배관·배선 전면 철거, 석면 조사, 보양·야간 작업까지 넣습니다.",
                ],
                "specs": [
                    ("철거 범위", "마감재·집기", "+ 바닥·천장·설비", "+ 배관·배선 전면"),
                    ("폐기물", "일반 처리, 반출 1회", "분리배출, 처리 증빙", "석면 조사, 유해물질 처리"),
                    ("장비·양중", "인력+소형 장비", "엘리베이터 양중 포함", "야간 작업, 리프트"),
                    ("안전·보양", "기본 보양", "방진·살수·소음 관리", "보양·먼지막·이웃 공지"),
                    ("포함 범위", "철거·반출", "+ 원상복구 확인", "+ 확인서·감리 확인"),
                ],
                "note": "폐기물량과 층수, 양중(엘리베이터 유무) 여건이 값을 가릅니다. 임대차 원상복구는 계약서에 적힌 범위를 먼저 확인해야 합니다.",
            },
            {
                "key": "demolish_small",
                "label": "멸실철거·해체신고 대상",
                "unit": "연면적",
                "ha": 180_000, "jung": 250_000, "sang": 350_000,
                "img": ["types/type-11-demolish-small.jpg"],
                "basis": "가설울타리·폐기물 처리·장비 반입 포함 (연면적 500㎡·높이 12m·3개층 이하 등)",
                "descs": [
                    "지상 구조물만 철거하고 가설울타리와 반출까지 처리합니다.",
                    "기초·지하 일부까지 철거하고 해체신고 대행, 방진·살수를 넣습니다.",
                    "파일·지하 전면 철거에 감리, 인접 건물 보호·계측까지 넣습니다.",
                ],
                "specs": [
                    ("철거 범위", "지상 구조물", "+ 기초·지하 일부", "+ 파일·지하 전면"),
                    ("폐기물", "반출·처리", "분리배출·증빙", "증빙+재활용 계획"),
                    ("장비", "인력+소형 굴삭기", "중형 장비·상차", "대형 장비·야간 반출"),
                    ("안전", "가설울타리", "+ 살수·방진", "+ 인접 건물 보호·계측"),
                    ("인허가", "해체신고 대행", "+ 감리(비상주)", "+ 구조 검토·감리"),
                ],
                "note": "해체신고 대상 소규모 건축물 기준입니다. 지하 구조물·기초 철거와 석면 함유 자재 조사는 별도로 잡히는 경우가 많습니다.",
            },
            {
                "key": "demolish_big",
                "label": "멸실철거·해체허가 대상",
                "unit": "연면적",
                "ha": 300_000, "jung": 400_000, "sang": 520_000,
                "img": ["types/type-12-demolish-big.jpg"],
                "basis": "해체계획서 심의·감리비·가설비계 반영 (해체허가 대상 대규모)",
                "descs": [
                    "해체계획서 기본안과 지상부 철거, 폐기물 처리까지 포함합니다.",
                    "계획서 심의와 비상주 감리, 가설비계·방진막을 넣은 사양입니다.",
                    "상주 감리, 지하·파일 전면 철거, 진동·소음 관리까지 넣은 사양입니다.",
                ],
                "specs": [
                    ("철거 범위", "지상부", "+ 지하 일부", "지하·파일 전면"),
                    ("폐기물", "처리·반출", "분리배출·증빙", "석면 처리, 재활용 계획"),
                    ("장비·가설", "기본 가설", "가설비계·방진막", "대형 가설, 야간·진동 관리"),
                    ("감리", "해체계획서", "비상주 감리", "상주 감리"),
                    ("인허가", "해체허가 대행", "심의 대응", "인접 건물 협의·계측"),
                ],
                "note": "1. 해체감리비는 건축주와 감리자 직접계약품목입니다. 상주·비상주 감리 지정과 현장 여건에 따라 별도 비용이 더해지며, 해체허가 대상은 계획서 심의 일정이 공사 기간을 정합니다.",
            },
        ],
    },
]

TYPE_INDEX = {t["key"]: t for g in GROUPS for t in g["types"]}
GRADE_NAMES = [("하", "실속형"), ("중", "표준형"), ("상", "고급형")]

PHOTOS = [
    {
        "src": "ref-warehouse-basic.jpg",
        "type": "경량철골 창고",
        "grade": "하 · 실속형",
        "desc": "은회색 샌드위치판넬 외장, 알루미늄 단창, 노출 홈통. 마감을 최소화하고 구조·기능만 맞춘 외관입니다.",
    },
    {
        "src": "ref-warehouse-premium.jpg",
        "type": "경량철골 창고",
        "grade": "상 · 고급형",
        "desc": "징크(세움대) 외장에 목재 톤 강조 패널, 검정 프레임 시스템창호, 조경·아스콘 포장까지 들어간 외관입니다.",
    },
    {
        "src": "ref-rc-standard.jpg",
        "type": "RC조 근생·상가",
        "grade": "중 · 표준형",
        "desc": "스타코와 벽돌 치장, 알루미늄 창호, 실외기 노출, 1층 쇼윈도와 어닝. 흔히 보는 근생 건물의 표준 마감입니다.",
    },
    {
        "src": "ref-rc-premium.jpg",
        "type": "RC조 단독주택",
        "grade": "상 · 고급형",
        "desc": "1층 석재(화강석) 마감과 2층 스타코, 대형 검정 프레임 창, 처마 마감과 조경까지 맞춘 사양입니다.",
    },
    {
        "src": "ref-interior-basic.jpg",
        "type": "상가·사무실 인테리어",
        "grade": "하 · 실속형",
        "desc": "노출 텍스 천장과 직부 패널등, 비닐계 바닥, 기성 집기. 개업 일정을 먼저 맞춘 실속 사양입니다.",
    },
    {
        "src": "ref-interior-premium.jpg",
        "type": "상가·사무실 인테리어",
        "grade": "상 · 고급형",
        "desc": "원목 바닥과 마이크로시멘트 벽, 간접조명·매립 조명, 석재 카운터와 황동 디테일. 설계와 조명이 들어간 사양입니다.",
    },
]

# ---------------------------------------------------------------- helpers


def won(v: int) -> str:
    """정적 표기용: 1,300,000 -> '130만 원', 175,000 -> '17만 5,000원'"""
    if v >= 10000:
        man = v / 10000
        txt = f"{int(man):,}" if man == int(man) else f"{man:,.1f}"
        if man == int(man):
            return f"{txt}만 원"
        # 17.5만 -> 17만 5,000원 형태로 풀어 씀
        whole = int(v // 10000)
        rest = int(v % 10000)
        return f"{whole:,}만 {rest:,}원"
    return f"{v:,}원"


def price(base: int, cls: str = "") -> str:
    c = f' class="{cls}"' if cls else ""
    return f'<span{c} data-won="{base}">{won(base)}</span>'


def fmt_total(v: int) -> str:
    """1,300,000,000 -> '13억 원' / 275,000,000 -> '2억 7,500만 원'"""
    v = int(round(v / 10000.0) * 10000)
    eok = v // 100_000_000
    man = int(round((v % 100_000_000) / 10000.0))
    if eok and man:
        return f"{eok}억 {man:,}만 원"
    if eok:
        return f"{eok}억 원"
    return f"{man:,}만 원"

def esc(s: str) -> str:
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


# ---------------------------------------------------------------- builders
# ---------------------------------------------------------------- 같은 평수·같은 구조, 다른 스펙
SPEC_CASES = [
    {
        "tag": "사례 A · 철골조 공장·창고",
        "title": "같은 100평, 같은 철골조",
        "sub": "적산서의 골조·면적·층고가 같아도, 아래 다섯 줄에서 갈립니다. 평당 270만 / 300만 / 350만 원.",
        "ha": 2_700_000, "jung": 3_000_000, "sang": 3_500_000, "area": 100,
        "rows": [
            ("①", "외장·지붕·단열", "판넬 두께·심재, 지붕재 종류",
             "판넬 75mm·도장 마감", "판넬 100mm·컬러강판, 보온 보강", "100~150mm+우레탄, 징크·메탈 지붕, 채광판"),
            ("②", "창호·기밀", "유리 구성·창틀 등급 — 결로와 냉난방비",
             "알루미늄 단창, 기밀 테이프 없음", "복층유리, 기본 기밀 처리", "시스템창호, 기밀 테이프, 자동문·에어커튼"),
            ("③", "바닥·내부 마감", "바닥 두께·마감 방식 — 지게차 하중·분진",
             "콘크리트 150mm, 흙손 1회", "200mm 쇠흙손, 줄눈 절단", "에폭시·하드너 코팅, 배수 구배"),
            ("④", "전기·설비 여유", "분전반 용량·회로 수·배관 노출/매립",
             "기본 배선, 여유 용량 거의 없음", "분전반 여유 20~30%, 조명 회로 분리", "여유 40% 이상, 장비 전원 별도 회로, 배관 매립"),
            ("⑤", "내구·방수·후레싱", "이음·모서리 마감 — 3~5년 뒤 누수·부식",
             "겹침부 코킹 최소, 기본 홈통", "후레싱·플래싱, 우레탄 방수", "이중 후레싱, 시트 방수, 부식 방지 도장"),
        ],
        "photos": [
            ("ref-warehouse-basic.jpg", "하 · 실속형", "판넬 75mm 외장, 단창, 노출 홈통"),
            ("ref-warehouse-premium.jpg", "상 · 고급형", "징크 외장, 시스템창호, 캐노피·조경"),
        ],
        "after": "판넬 이음부 결로로 심재가 젖고, 처마 후레싱에서 물이 새면 내부 집기와 전기 설비를 옮긴 뒤 보수해야 합니다. 보수 범위가 넓어지면 처음 차액을 넘어서는 경우가 많습니다.",
    },
    {
        "tag": "사례 B · RC조 근생·상가",
        "title": "같은 60평, 같은 RC조",
        "sub": "철근콘크리트 골조와 층수는 같아도 마감·설비에서 갈립니다. 평당 630만 / 720만 / 840만 원.",
        "ha": 6_300_000, "jung": 7_200_000, "sang": 8_400_000, "area": 60,
        "rows": [
            ("①", "외장·지붕·단열", "외벽 마감재, 단열 두께·성능",
             "스타코+도장, 단열 100mm", "세라믹 타일 일부, 단열 120mm", "석재·커튼월, 단열 150mm+기밀"),
            ("②", "창호·기밀", "창틀 등급·유리 구성 — 결로·소음·냉난방비",
             "알루미늄 이중창", "시스템창호 일부, 방범·방충", "전층 시스템창호, 3중유리"),
            ("③", "바닥·내부 마감", "바닥재·계단·공용부 마감",
             "기본 몰탈·도장", "타일·화강석 계단", "수입 타일, 조명 설계"),
            ("④", "전기·설비 여유", "수전 용량·배관 방식·승강기",
             "기본 위생·전기, 여유 최소", "에어컨 배관, 승강기 옵션", "중앙공조, 소방·보안, 비상발전"),
            ("⑤", "내구·방수·후레싱", "옥상 방수 방식·외벽 코킹",
             "옥상 방수 1회, 코킹", "우레탄 2회, 후레싱", "시트+우레탄, 드레인·환기구 마감"),
        ],
        "photos": [
            ("ref-rc-standard.jpg", "중 · 표준형", "스타코·벽돌 치장, 이중창, 실외기 노출"),
            ("ref-rc-premium.jpg", "상 · 고급형", "석재 마감, 대형 시스템창호, 처마 마감"),
        ],
        "after": "옥상 방수와 외벽 코킹이 먼저 손상됩니다. 임대 중인 상가라면 누수 한 번에 임차인 보증금·임대료 분쟁으로 번지고, 보수 기간에는 임대료를 받지 못합니다.",
    },
    {
        "tag": "사례 C · 상가·사무실 인테리어",
        "title": "같은 30평, 같은 인테리어",
        "sub": "같은 평수·같은 업종이어도 마감과 설비 용량에서 갈립니다. 평당 120만 / 190만 / 260만 원.",
        "ha": 1_200_000, "jung": 1_900_000, "sang": 2_600_000, "area": 30,
        "rows": [
            ("①", "천장·벽(단열·차음)", "천장 구조·차음재 — 소음과 냉난방",
             "텍스 천장, 도장벽", "경량철골+석고, 부분 흡음", "이중 석고+차음재, 간접조명"),
            ("②", "창호·출입문(기밀·방음)", "창호 유지 여부, 도어 등급",
             "기존 창호 유지, 기본 도어", "복층유리, 방음 도어", "시스템창호, 자동문, 방음 이중문"),
            ("③", "바닥·내부 마감", "바닥재·몰딩·문선 마감",
             "비닐(1.8T), 걸레받이", "강마루·타일, 문선 마감", "원목·석재 타일, 무몰딩"),
            ("④", "전기·설비 용량·배관", "분전반 여유, 배관 재질·매립 여부",
             "기본 배선, 콘센트 최소", "회로 분리, 에어컨 배관", "여유 40%, 급수 PP-C·스테인리스, 배관 매립"),
            ("⑤", "방수·마감 디테일", "욕실·주방 방수, 점검구",
             "욕실 기본 방수, 실리콘 마감", "욕실 2겹 방수, 배수 구배", "시트 방수, 드라이에어리어, 점검구"),
        ],
        "photos": [
            ("ref-interior-basic.jpg", "하 · 실속형", "노출 텍스 천장, 직부등, 비닐 바닥"),
            ("ref-interior-premium.jpg", "상 · 고급형", "간접조명, 원목 바닥, 석재 카운터"),
        ],
        "after": "급수 배관 재질과 욕실 방수가 하자를 가릅니다. 개업 후에 배관을 바꾸려면 천장·바닥을 다시 뜯어야 하고, 그 기간에는 영업이 멈춥니다.",
    },
]


def build_spec_section() -> str:
    cases = []
    for c in SPEC_CASES:
        rows = []
        for no, label, why, h, m, s_ in c["rows"]:
            rows.append(
                f"""                  <tr>
                    <th scope="row"><span class="spec-no">{no}</span>{esc(label)}<span class="spec-why">{esc(why)}</span></th>
                    <td data-label="하 · 실속형">{esc(h)}</td>
                    <td data-label="중 · 표준형">{esc(m)}</td>
                    <td data-label="상 · 고급형">{esc(s_)}</td>
                  </tr>"""
            )

        pairs = []
        for src, label, desc in c["photos"]:
            pairs.append(
                f"""                <figure class="spec-pair__fig">
                  <img src="assets/{src}" alt="{esc(c['tag'])} {esc(label)} 마감 참고 이미지" loading="lazy" width="1536" height="1024">
                  <figcaption><b>{esc(label)}</b> {esc(desc)}</figcaption>
                </figure>"""
            )

        cases.append(
            f"""        <article class="spec-case" data-ha="{c['ha']}" data-jung="{c['jung']}" data-sang="{c['sang']}" data-area="{c['area']}">
          <header class="spec-case__head">
            <p class="spec-case__tag">{esc(c['tag'])}</p>
            <h3>{esc(c['title'])}</h3>
            <p class="spec-case__sub">{esc(c['sub'])}</p>
          </header>

          <ul class="spec-case__totals">
            <li class="spec-total spec-total--low"><span>하 · 실속형</span><b class="js-ha">{fmt_total(c['ha'] * c['area'])}</b></li>
            <li class="spec-total spec-total--mid"><span>중 · 표준형</span><b class="js-jung">{fmt_total(c['jung'] * c['area'])}</b></li>
            <li class="spec-total spec-total--high"><span>상 · 고급형</span><b class="js-sang">{fmt_total(c['sang'] * c['area'])}</b></li>
          </ul>
          <p class="spec-case__diff">
            하에서 중으로 올리면 <b class="js-diff-mid">{fmt_total((c['jung'] - c['ha']) * c['area'])}</b>, 상까지 올리면 <b class="js-diff-high">{fmt_total((c['sang'] - c['ha']) * c['area'])}</b> 차이입니다.
            (<span class="js-area">{c['area']}</span>평 · VAT 별도)
          </p>

          <div class="std-table-wrap">
            <table class="std-table spec-table">
              <caption class="sr-only">{esc(c['title'])} — 등급별 다섯 가지 차이</caption>
              <thead>
                <tr>
                  <th scope="col">같은 조건에서 갈리는 지점</th>
                  <th scope="col">하 · 실속형</th>
                  <th scope="col">중 · 표준형</th>
                  <th scope="col">상 · 고급형</th>
                </tr>
              </thead>
              <tbody>
{chr(10).join(rows)}
              </tbody>
            </table>
          </div>

          <div class="spec-pair">
{chr(10).join(pairs)}
          </div>
          <p class="spec-pair__cap">위 이미지는 마감 사양 이해를 돕기 위한 대표 참고 이미지입니다. 같은 평수·같은 구조에서 등급이 바뀔 때 겉으로 보이는 차이를 비교한 것입니다.</p>

          <p class="spec-case__after"><b>3~5년 뒤</b> {esc(c['after'])}</p>
        </article>"""
        )

    return f"""  <!-- ============ 1. 같은 평수·같은 구조, 다른 스펙 ============ -->
  <section class="section section--soft" id="spec">
    <div class="wrap">
      <div class="section-head">
        <p class="eyebrow">1. 같은 평수 · 같은 구조, 다른 스펙</p>
        <h2>평수도 골조도 같은데<br>왜 단가와 퀄리티가 다를까</h2>
        <p>
          견적서 세 장의 총액이 1억씩 벌어져도, 적산서에는 똑같이 '철골조 100평'이라고 적혀 있습니다.
          차이는 숫자가 아니라 <b>다섯 줄의 스펙</b>에서 생깁니다. 같은 면적·같은 구조를 기준으로 나란히 놓고 비교해 보세요.
        </p>
      </div>

      <div class="spec-cases">
{chr(10).join(cases)}
      </div>

      <div class="spec-message">
        <p class="eyebrow">왜 이걸 먼저 봐야 하나</p>
        <h3>겉보기엔 같아도, 스펙이 다르면<br>싸 보이는 견적이 나중에 청구서로 돌아옵니다</h3>
        <p>
          총액이 낮은 견적은 대개 ①~⑤ 중 어딘가가 비어 있습니다. 그 빈칸은 준공 직후가 아니라
          <b>3~7년 사이</b>에 드러납니다 — 결로, 누수, 바닥 크랙, 전기 증설, 배관 교체.
          그때는 이미 준공됐고, 보수하려면 마감을 뜯고 설비를 옮겨야 합니다.
        </p>
        <ul class="spec-message__list">
          <li><b>견적서에서 먼저 찾아볼 단어</b> — 판넬 두께(mm), 유리 구성(복층·3중), 분전반 용량(A), 배관 재질(PB·PP-C·스테인리스), 방수 방식(도막·시트), 후레싱 유무</li>
          <li><b>이 단어가 없으면</b> — 그 공종은 '나중에 추가'로 남아 있을 가능성이 큽니다</li>
          <li><b>비교는 총액이 아니라 같은 줄끼리</b> — 등급을 맞춰 놓고 비교해야 진짜 차액이 보입니다</li>
        </ul>
        <a class="btn btn--primary btn--sm" href="index.html#apply">내 견적서로 이 다섯 줄 확인받기</a>
      </div>
    </div>
  </section>
"""

def build_region_section() -> str:
    chips = []
    for r in REGIONS:
        checked = " checked" if r["key"] == "busan" else ""
        chips.append(
            f"""        <label class="region">
          <input type="radio" name="region" value="{r['key']}"{checked}>
          <span class="region__name">{r['name']}</span>
          <span class="region__sub">{r['sub']}</span>
          <span class="region__rate">{r['rate']}</span>
        </label>"""
        )

    notes = []
    for r in REGIONS:
        on = " is-on" if r["key"] == "busan" else ""
        why = "".join(f"\n              <li>{esc(x)}</li>" for x in r["why"])
        notes.append(
            f"""          <article class="region-note{on}" data-region="{r['key']}">
            <h3>{r['name']} <span class="region-note__rate">{r['rate']}</span></h3>
            <p class="region-note__spread">{r['spread']}</p>
            <ul>{why}
            </ul>
            <p class="region-note__watch">현장 메모 — {esc(r['watch'])}</p>
          </article>"""
        )

    return f"""  <!-- ============ 1. 지역 보정 ============ -->
  <section class="section" id="region">
    <div class="wrap">
      <div class="section-head">
        <p class="eyebrow">2. 지역 보정</p>
        <h2>같은 도면이라도 지역에 따라<br>평당가가 15~20% 벌어집니다</h2>
        <p>부산·울산·경남을 100% 기준으로 두고, 인건비·자재 물류비·장비 조달·현장 여건 차이를 보정률로 반영했습니다. 권역을 고르면 아래 모든 표의 평당가와 총액이 함께 바뀝니다.</p>
      </div>

      <div class="region-picker" role="radiogroup" aria-label="권역 선택">
{chr(10).join(chips)}
      </div>

      <div class="region-notes" aria-live="polite">
{chr(10).join(notes)}
      </div>

      <p class="region-foot">
        지역 보정률은 공개 고시 단가가 아니라, 실제 견적에서 형성되는 차이를 정리한 <b>참고치</b>입니다.
        같은 권역 안에서도 도심·외곽, 진입로 폭, 지반 상태에 따라 다시 달라집니다.
      </p>
    </div>
  </section>
"""


def build_picker() -> str:
    out = []
    first = True
    for g in GROUPS:
        chips = []
        for t in g["types"]:
            on = " is-on" if first else ""
            pressed = "true" if first else "false"
            chips.append(
                f"""          <button type="button" class="std-chip{on}" data-target="panel-{t['key']}" aria-pressed="{pressed}">{t['label']}</button>"""
            )
            first = False
        out.append(
            f"""        <div class="std-group">
          <h3 class="std-group__title">{g['title']}</h3>
          <div class="std-chips">
{chr(10).join(chips)}
          </div>
        </div>"""
        )
    return "\n".join(out)


def build_panels() -> str:
    out = []
    first = True
    for g in GROUPS:
        for t in g["types"]:
            on = " is-on" if first else ""
            out.append(build_panel(g["title"], t, on))
            first = False
    return "\n".join(out)


def build_panel(cat: str, t: dict, on: str) -> str:
    prices = [(t["ha"], "하", "실속형"), (t["jung"], "중", "표준형"), (t["sang"], "상", "고급형")]
    cards = []
    for i, (val, gname, gsub) in enumerate(prices):
        cards.append(
            f"""            <div class="grade grade--{['low', 'mid', 'high'][i]}">
              <p class="grade__tag">{gname} <span>{gsub}</span></p>
              <p class="grade__price">{price(val)}<span class="grade__unit">/평</span></p>
              <p class="grade__desc">{esc(t['descs'][i])}</p>
            </div>"""
        )

    rows = []
    for label, h, m, s in t["specs"]:
        rows.append(
            f"""              <tr>
                <th scope="row">{esc(label)}</th>
                <td data-label="하 · 실속형">{esc(h)}</td>
                <td data-label="중 · 표준형">{esc(m)}</td>
                <td data-label="상 · 고급형">{esc(s)}</td>
              </tr>"""
        )

    imgs = ""
    if t["img"]:
        figs = []
        for src in t["img"]:
            figs.append(
                f"""              <figure class="std-photo std-photo--inline">
                <img src="assets/{src}" alt="{esc(t['label'])} 유형 대표 참고 이미지" loading="lazy" width="1200" height="800">
                <figcaption><b>{esc(t['label'])}</b> 유형 대표 참고 이미지</figcaption>
              </figure>"""
            )
        imgs = f"""
          <div class="std-photos std-photos--single">
{chr(10).join(figs)}
          </div>"""

    return f"""        <article class="std-panel{on}" id="panel-{t['key']}" data-key="{t['key']}">
          <header class="std-panel__head">
            <p class="std-panel__cat">{cat}</p>
            <h3>{t['label']}</h3>
            <p class="std-panel__meta">기준 면적 · {t['unit']} 1평당 · VAT 별도 · 부지 정비·인허가·설계·감리 별도</p>
          </header>

          <div class="grade-cards">
{chr(10).join(cards)}
          </div>

          <p class="std-total" data-total="{t['ha']}|{t['jung']}|{t['sang']}"><b>총 예상 금액</b> 평수를 넣으면 등급별 총액을 보여드립니다.</p>

          <div class="std-table-wrap">
            <table class="std-table">
              <caption class="sr-only">{t['label']} 등급별 자재·공법 차이</caption>
              <thead>
                <tr>
                  <th scope="col">구분</th>
                  <th scope="col">하 · 실속형</th>
                  <th scope="col">중 · 표준형</th>
                  <th scope="col">상 · 고급형</th>
                </tr>
              </thead>
              <tbody>
{chr(10).join(rows)}
              </tbody>
            </table>
          </div>

          <p class="std-panel__note"><b>확인할 점</b> {esc(t['note'])}</p>{imgs}

          <footer class="std-panel__foot">
            <a class="btn btn--primary btn--sm std-apply" href="index.html#apply" data-key="{t['key']}">이 조건으로 무료 견적 진단 신청하기</a>
            <a class="btn btn--ghost btn--sm" href="index.html#calc">간이 계산기에서 평수로 계산</a>
          </footer>
        </article>"""


def build_summary() -> str:
    rows = []
    for g in GROUPS:
        rows.append(
            f"""              <tr class="std-sum__group"><th scope="row" colspan="5">{g['title']}</th></tr>"""
        )
        for t in g["types"]:
            rows.append(
                f"""              <tr>
                <th scope="row">{t['label']}<span class="std-sum__unit">{t['unit']} 기준</span></th>
                <td data-label="하 · 실속형">{price(t['ha'])}</td>
                <td data-label="중 · 표준형">{price(t['jung'])}</td>
                <td data-label="상 · 고급형">{price(t['sang'])}</td>
                <td data-label="포함 기준" class="std-sum__basis">{esc(t['basis'])}</td>
              </tr>"""
            )

    return f"""  <!-- ============ 3. 12유형 한눈에 ============ -->
  <section class="section section--soft" id="summary">
    <div class="wrap">
      <div class="section-head">
        <p class="eyebrow">4. 12개 유형 한눈에 보기</p>
        <h2>내 공사가 어느 줄에 있는지<br>먼저 찾아보세요</h2>
        <p>선택한 권역(<b id="regionLabelSum">부산·울산·경남 100%</b>)이 그대로 반영된 표입니다. 평당가 기준은 VAT 별도입니다.</p>
      </div>

      <div class="std-table-wrap std-table-wrap--sum">
        <table class="std-table std-table--sum">
          <caption class="sr-only">공사유형 12종 평당가 상·중·하 요약표</caption>
          <thead>
            <tr>
              <th scope="col">공사 유형</th>
              <th scope="col">하 · 실속형</th>
              <th scope="col">중 · 표준형</th>
              <th scope="col">상 · 고급형</th>
              <th scope="col">포함 기준</th>
            </tr>
          </thead>
          <tbody>
{chr(10).join(rows)}
          </tbody>
        </table>
      </div>

      <p class="std-sum__note">
        하·상 값은 메인 페이지 <a href="index.html#calc">간이 적정가 계산기</a>와 같은 기준단가를 씁니다(계산기는 평수에 따른 규모 보정을 한 번 더 했습니다).
        중은 그 사이의 표준값으로, 실제 견적이 가장 자주 몰리는 구간입니다.
      </p>
    </div>
  </section>
"""


def build_photos() -> str:
    figs = []
    for p in PHOTOS:
        figs.append(
            f"""        <figure class="std-photo">
          <img src="assets/{p['src']}" alt="{esc(p['type'])} {esc(p['grade'])} 마감 참고 이미지" loading="lazy" width="1536" height="1024">
          <figcaption>
            <span class="std-photo__badge">{esc(p['type'])} · {esc(p['grade'])}</span>
            <span class="std-photo__desc">{esc(p['desc'])}</span>
            <span class="std-photo__cap">마감 사양 이해를 돕기 위한 대표 참고 이미지입니다. 특정 현장의 실물 사진이 아닙니다.</span>
          </figcaption>
        </figure>"""
        )
    return f"""  <!-- ============ 4. 등급별 시공 참고 이미지 ============ -->
  <section class="section" id="photos">
    <div class="wrap">
      <div class="section-head">
        <p class="eyebrow">5. 등급별 시공 참고 이미지</p>
        <h2>같은 건물이라도<br>이 차이에서 값이 갈립니다</h2>
        <p>등급이 바뀔 때 눈에 보이는 부분이 무엇인지 비교해 보세요. 아래 이미지는 마감 사양을 설명하기 위해 만든 대표 이미지이며, 실제 시공 사진이 아닙니다.</p>
      </div>

      <div class="std-photo-grid">
{chr(10).join(figs)}
      </div>

      <div class="std-cta-row">
        <a class="btn btn--primary" href="index.html#apply">이 조건으로 무료 견적 진단 신청하기</a>
        <a class="btn btn--ghost" href="#types">유형별 상세 표로 돌아가기</a>
      </div>
    </div>
  </section>
"""


def build_notes() -> str:
    return """  <!-- ============ 5. 이 표를 읽는 법 ============ -->
  <section class="section section--soft" id="howto">
    <div class="wrap">
      <div class="section-head">
        <p class="eyebrow">6. 이 표를 읽는 법</p>
        <h2>평당가 하나로 견적이 정해지지는 않습니다</h2>
        <p>이 표는 견적서를 처음 받았을 때 "이 금액이 어느 선인지" 가늠하는 도구입니다. 같은 평당가라도 무엇이 들어 있고 무엇이 빠졌는지에 따라 실제 손익은 달라집니다.</p>
      </div>

      <div class="howto-grid">
        <article class="howto-item">
          <h3><span class="no">01</span> 이 표에 들어 있는 것</h3>
          <p>골조, 외장, 단열, 창호, 내부 마감, 기본 설비와 전기. 유형별 '포함 범위' 줄에 적힌 항목까지입니다.</p>
        </article>
        <article class="howto-item">
          <h3><span class="no">02</span> 빠져 있는 것</h3>
          <p>부지 정지·토목, 우수관로, 인허가·설계·감리, 한전 전기 인입·수전설비, 소방 증설, 조경, 가구·집기, 부가세(VAT).</p>
        </article>
        <article class="howto-item">
          <h3><span class="no">03</span> 등급을 가르는 기준</h3>
          <p>단열재 두께와 성능, 외장재 종류(판넬·스타코·징크·석재), 창호 등급(단창·복층·시스템·3중), 설비 범위, 마감재 등급입니다.</p>
        </article>
        <article class="howto-item">
          <h3><span class="no">04</span> 숫자가 낮아 보일 때</h3>
          <p>하 등급보다 낮은 평당가는 대개 무언가 빠져 있습니다. 누락 공종은 착공 뒤 추가금으로 돌아옵니다.</p>
        </article>
        <article class="howto-item">
          <h3><span class="no">05</span> 숫자가 높아 보일 때</h3>
          <p>상 등급을 넘는 평당가는 특별 사양(지하층·승강기·대형 스팬·수입 마감)이 있는지, 단가가 과한지 확인할 지점입니다.</p>
        </article>
        <article class="howto-item">
          <h3><span class="no">06</span> 지역 보정의 한계</h3>
          <p>권역 보정은 평균적인 차이입니다. 실제 견적은 현장 진입로·지반·층고·인허가 조건에 따라 달라질 수 있습니다.</p>
        </article>
      </div>

      <div class="notice-box">
        <b>참고 기준 고지</b>
        <p>
          이 페이지의 평당가는 2026년 12월 기준(시중노임 2026.9.1, 자재 2026.12)과 접수된 견적 사례를 토대로 정리한 <b>참고 기준</b>이며,
          정부 고시 단가나 법정 기준이 아닙니다. 실제 견적은 현장 진입로·지반·층고·인허가 조건, 공사 시기, 자재 수급 상황에 따라
          달라질 수 있습니다. 계약 전 단가·누락 공종·특약 조항은 반드시 견적서 원문으로 확인하세요.
        </p>
      </div>

      <div class="faq">
        <details>
          <summary>하·중·상 중 어디를 기준으로 봐야 하나요?</summary>
          <p>처음 견적을 받았다면 <b>중(표준형)</b>을 기준으로 보세요. 중보다 낮으면 빠진 공종이 있는지, 중보다 높으면 사양이 올라간 부분이 있는지 확인하면 됩니다. 예산이 정해져 있다면 하 등급에서 무엇을 포기하고 무엇을 남길지 정하는 편이 현실적입니다.</p>
        </details>
        <details>
          <summary>평당가에 부가세가 포함인가요?</summary>
          <p>아니요. 이 표의 모든 금액은 <b>VAT 별도</b>입니다. 견적서 총액이 부가세 포함인지 별도인지 먼저 확인하세요. 포함·별도 차이만으로 10%가 달라집니다.</p>
        </details>
        <details>
          <summary>철거는 왜 평당가만으로 부족한가요?</summary>
          <p>철거는 면적보다 <b>폐기물량·구조·양중 여건</b>이 값을 정합니다. 같은 100평이라도 철근콘크리트인지 목구조인지, 엘리베이터가 있는지, 지하 구조물이 있는지에 따라 두 배 이상 벌어집니다. 이 표는 같은 조건에서 비교하는 기준선으로만 쓰세요.</p>
        </details>
        <details>
          <summary>지역 보정률은 어디서 나온 값인가요?</summary>
          <p>공개된 고시 단가가 아니라, 실제 접수된 견적과 시중노임·자재 유통가를 권역별로 비교해 정리한 참고치입니다. 수도권 +5~10%, 제주·도서 +15~25%처럼 <b>폭으로</b> 이해하시고, 자기 현장의 정확한 값은 견적서 단가 대조로 확인하세요.</p>
        </details>
        <details>
          <summary>이 표와 실제 견적이 크게 다르면 어떻게 하나요?</summary>
          <p>차이가 나는 이유는 대개 셋 중 하나입니다. ① 빠진 공종이 있다 ② 사양(등급)이 다르다 ③ 단가가 과하다. 견적서를 보내주시면 이 표를 기준으로 어느 쪽인지 갈라서 짚어 드립니다.</p>
        </details>
      </div>
    </div>
  </section>
"""


def build_doc() -> str:
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>평당가 상·중·하 · 지역별 기준표 | 바른건축견적연구소</title>
<meta name="description" content="공사유형 12종의 평당가를 하(실속형)·중(표준형)·상(고급형) 3단계로 나누고, 등급을 가르는 자재·공법 차이와 권역별 보정률(수도권 +5~10%, 제주·도서 +15~25%)을 함께 정리한 참고 기준표입니다.">
<meta name="color-scheme" content="light only">
<meta name="supported-color-schemes" content="light">
<meta name="theme-color" content="#FAF8F5">
<meta name="darkreader-lock">
<style>/* 첫 페인트부터 라이트 고정 — 휴대폰 다크 모드·강제 반전 방지 */html,body{{background:#FAF8F5;background-color:#FAF8F5;color:#1E242B;color-scheme:light only}}</style>
<link rel="canonical" href="https://bareungyeonjeok.co.kr/standards.html">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">

<meta property="og:type" content="article">
<meta property="og:site_name" content="바른건축견적연구소">
<meta property="og:title" content="평당가 상·중·하 · 지역별 기준표">
<meta property="og:description" content="같은 평수인데 왜 두 배가 나올까. 등급(실속·표준·고급)과 지역 보정을 나눠 보면 보입니다. 공사유형 12종 기준표.">
<meta property="og:url" content="https://bareungyeonjeok.co.kr/standards.html">
<meta property="og:image" content="https://bareungyeonjeok.co.kr/assets/og.png">
<meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="평당가 상·중·하 · 지역별 기준표 | 바른건축견적연구소">
<meta name="twitter:image" content="https://bareungyeonjeok.co.kr/assets/og.png">

<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard-dynamic-subset.min.css">
<link rel="stylesheet" href="assets/style.css?v={V_CSS}">
<script>document.documentElement.classList.add('js');</script>

<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "Article",
  "headline": "평당가 상·중·하 · 지역별 기준표",
  "description": "공사유형 12종의 평당가를 하(실속형)·중(표준형)·상(고급형)으로 나누고 지역별 보정률과 자재·공법 차이를 정리한 참고 기준표",
  "inLanguage": "ko",
  "author": {{ "@type": "Organization", "name": "바른건축견적연구소" }},
  "publisher": {{ "@type": "Organization", "name": "바른건축견적연구소" }},
  "mainEntityOfPage": "https://bareungyeonjeok.co.kr/standards.html",
  "datePublished": "2026-12-15",
  "dateModified": "2026-12-16"
}}
</script>
</head>

<body>

<!-- ============ 상단 바 ============ -->
<header class="topbar">
  <div class="wrap topbar__inner">
    <a class="brand" href="index.html" aria-label="바른건축견적연구소 홈">
      <svg viewBox="0 0 64 64" aria-hidden="true">
        <defs>
          <linearGradient id="brandGoldTop" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stop-color="#E6C68F"/>
            <stop offset="1" stop-color="#BC9558"/>
          </linearGradient>
        </defs>
        <rect width="64" height="64" rx="14" fill="#1B2A4A"/>
        <path d="M32 15.15 L46.5 24.1 L46.5 48.85 L17.5 48.85 L17.5 24.1 Z" fill="none" stroke="url(#brandGoldTop)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M24.9 35.6 L29.85 40.4 L39.9 29.7" fill="none" stroke="#FFFFFF" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>
      </svg>
      <span>바른건축견적연구소</span>
    </a>
    <nav class="topbar__nav" aria-label="주요 메뉴">
      <a href="index.html#requests">접수 현황</a>
      <a href="index.html#cases">검증 사례</a>
      <a href="index.html#calc">적정가 계산기</a>
      <a href="standards.html" class="is-current" aria-current="page">평단가 기준표</a>
      <a href="index.html#faq">자주 묻는 질문</a>
    </nav>
    <a class="btn btn--primary btn--sm topbar__cta" href="index.html#apply">무료 진단 신청</a>
  </div>
</header>

<main id="top">

  <!-- ============ 히어로 ============ -->
  <section class="std-hero">
    <div class="wrap std-hero__inner">
      <p class="eyebrow">평당가 기준표 · 2026년 12월 기준(시중노임 2026.9.1, 자재 2026.12)</p>
      <h1>같은 100평인데<br>왜 두 배 차이가 날까,<br><span class="hl">등급</span>과 <span class="hl2">지역</span>을 나눠 보면 보입니다</h1>
      <p class="std-hero__sub">
        공사유형 12종 × 등급 3단계(하·중·상) × 권역 5곳.
        어떤 자재와 공법이 값을 가르는지, 같은 줄에 나란히 적었습니다.
      </p>
      <div class="std-hero__cta">
        <a class="btn btn--primary" href="#spec">같은 평수, 왜 값이 다를까</a>
        <a class="btn btn--line" href="#types">유형별 상·중·하 표 보기</a>
        <a class="btn btn--line" href="index.html#calc">30초 적정가 계산기</a>
      </div>
      <ul class="std-hero__meta">
        <li>12개 공사유형</li>
        <li>등급 3단계 · 권역 5곳</li>
        <li>같은 평수 스펙 비교 3사례</li>
        <li>VAT 별도 · 참고 기준</li>
      </ul>

      <nav class="std-jump" aria-label="페이지 목차">
        <a href="#spec">① 같은 평수, 다른 스펙</a>
        <a href="#region">② 지역 보정</a>
        <a href="#types">③ 유형별 상·중·하</a>
        <a href="#summary">④ 12유형 요약</a>
        <a href="#photos">⑤ 참고 이미지</a>
        <a href="#howto">⑥ 읽는 법</a>
      </nav>
    </div>
  </section>

{build_spec_section()}
{build_region_section()}
  <!-- ============ 2. 유형별 상·중·하 ============ -->
  <section class="section" id="types">
    <div class="wrap">
      <div class="section-head">
        <p class="eyebrow">3. 유형별 평당가 상·중·하</p>
        <h2>공사 유형을 고르면<br>등급이 갈리는 지점이 보입니다</h2>
        <p>왼쪽(모바일은 위)에서 유형을 고르면, 그 유형의 세 등급 평당가와 자재·공법 차이를 표로 보여드립니다. 표의 숫자는 선택한 권역 보정이 반영된 값입니다.</p>
      </div>

      <div class="std-toolbar">
        <div class="std-toolbar__area">
          <label for="stdArea">평수</label>
          <input id="stdArea" type="number" inputmode="numeric" min="1" max="2000" step="1" value="100" aria-describedby="stdAreaHint">
          <span>평</span>
        </div>
        <p class="std-toolbar__hint" id="stdAreaHint">평수를 넣으면 선택한 유형의 등급별 총 예상 금액이 표 위에 표시됩니다. (VAT 별도)</p>
      </div>

      <div class="std-picker">
{build_picker()}
      </div>

      <div class="std-panels">
{build_panels()}
      </div>
    </div>
  </section>

{build_summary()}
{build_photos()}
{build_notes()}

  <!-- ============ 최종 CTA ============ -->
  <section class="final">
    <div class="wrap">
      <h2>내 견적이 하·중·상<br>어디에 있는지 확인하세요</h2>
      <p>견적서 1장이면 됩니다. 업체명은 가리셔도 됩니다.</p>
      <a class="btn btn--primary btn--block" href="index.html#apply">무료 진단 신청하기</a>
    </div>
  </section>

</main>

<!-- ============ 푸터 ============ -->
<footer class="footer">
  <div class="wrap">
    <div class="footer__top">
      <a class="brand" href="index.html">
        <svg viewBox="0 0 64 64" aria-hidden="true" style="width:26px;height:26px">
          <defs>
            <linearGradient id="brandGoldFoot" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0" stop-color="#E6C68F"/>
              <stop offset="1" stop-color="#BC9558"/>
            </linearGradient>
          </defs>
          <rect width="64" height="64" rx="14" fill="#1B2A4A"/>
          <path d="M32 15.15 L46.5 24.1 L46.5 48.85 L17.5 48.85 L17.5 24.1 Z" fill="none" stroke="url(#brandGoldFoot)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M24.9 35.6 L29.85 40.4 L39.9 29.7" fill="none" stroke="#FFFFFF" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        <span>바른건축견적연구소</span>
      </a>
      <div class="footer__links">
        <a href="index.html">홈</a>
        <a href="index.html#calc">적정가 계산기</a>
        <a href="index.html#apply">무료 진단 신청</a>
        <a href="https://www.instagram.com/bareun_gyeonjeok/" target="_blank" rel="noopener">인스타그램 @bareun_gyeonjeok</a>
        <a href="https://www.youtube.com/@bareun_gyeonjeok" target="_blank" rel="noopener">유튜브 @bareun_gyeonjeok</a>
        <a href="mailto:bareun.gyeonjeok@gmail.com">bareun.gyeonjeok@gmail.com</a>
      </div>
    </div>

    <div class="footer__legal">
      <p>이 페이지의 평당가는 2026년 12월 기준(시중노임 2026.9.1, 자재 2026.12)과 접수 견적 사례를 토대로 정리한 참고 기준이며, 정부 고시 단가나 법정 기준이 아닙니다. 실제 견적은 현장 진입로·지반·층고·인허가 조건에 따라 달라질 수 있습니다.</p>
      <p>바른건축견적연구소는 건축주가 제출한 타사 견적서를 기준으로 시세·법령 대조를 통해 1차 진단서를 작성합니다. 계약·시공·하자에 대한 책임은 해당 시공사에 있으며, 본 진단은 법률 자문이나 감정평가를 대체하지 않습니다.</p>
      <p>© 2026 바른건축견적연구소. All rights reserved.</p>
    </div>
  </div>
</footer>

<div class="toast" id="toast" role="status" aria-live="polite"></div>

<script src="assets/standards.js?v={V_JS}"></script>
</body>
</html>
"""


if __name__ == "__main__":
    html = build_doc()
    OUT.write_text(html, encoding="utf-8")
    print(f"wrote {OUT} ({len(html):,} chars, {html.count(chr(10)) + 1} lines)")
