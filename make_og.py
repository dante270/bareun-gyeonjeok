# -*- coding: utf-8 -*-
"""바른견적연구소 랜딩페이지 OG 이미지(1200x630) 생성."""
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 630
NAVY = (27, 42, 74)
NAVY_DEEP = (18, 29, 52)
ORANGE = (255, 111, 15)
GOLD = (212, 175, 55)
WHITE = (255, 255, 255)
MUTED = (176, 187, 206)

FB = "/workspace/work/dante_contract/NotoSansKR-Bold.ttf"
FR = "/workspace/work/dante_contract/NotoSansKR-Regular.ttf"
FM = "/workspace/work/dante_contract/NotoSansKR-Medium.ttf"
FK = "/workspace/work/dante_contract/NotoSansKR-Black.ttf"

img = Image.new("RGB", (W, H), NAVY)
d = ImageDraw.Draw(img)

# 배경 그라데이션 느낌의 세로 밴드
for y in range(H):
    t = y / H
    c = tuple(int(NAVY[i] * (1 - t * 0.55) + NAVY_DEEP[i] * (t * 0.55)) for i in range(3))
    d.line([(0, y), (W, y)], fill=c)

# 우측 상단 골드 원형 장식
d.ellipse([880, -180, 1420, 360], outline=(212, 175, 55, 60), width=2)
d.ellipse([820, -120, 1360, 420], outline=(255, 255, 255), width=1)


def mark(cx, cy, s):
    """지붕(골드) + 체크(화이트) 심볼."""
    # 지붕
    d.line([(cx - s, cy), (cx, cy - s * 0.78)], fill=GOLD, width=int(s * 0.22), joint="curve")
    d.line([(cx, cy - s * 0.78), (cx + s, cy)], fill=GOLD, width=int(s * 0.22), joint="curve")
    # 체크
    d.line([(cx - s * 0.42, cy + s * 0.34), (cx - s * 0.05, cy + s * 0.72)], fill=WHITE, width=int(s * 0.24), joint="curve")
    d.line([(cx - s * 0.05, cy + s * 0.72), (cx + s * 0.60, cy + s * 0.02)], fill=WHITE, width=int(s * 0.24), joint="curve")


# 브랜드 헤더
mark(96, 96, 26)
f_brand = ImageFont.truetype(FB, 34)
d.text((136, 74), "바른견적연구소", font=f_brand, fill=WHITE)
f_tag = ImageFont.truetype(FR, 21)
d.text((137, 118), "건축주 편에서 보는 견적 검증", font=f_tag, fill=MUTED)

# 메인 카피
f_h = ImageFont.truetype(FK, 62)
d.text((90, 214), "시공사 견적서,", font=f_h, fill=WHITE)
d.text((90, 292), "도장 찍기 전에", font=f_h, fill=WHITE)
d.text((90, 370), "딱 1번만", font=f_h, fill=GOLD)
w_last = d.textlength("딱 1번만", font=f_h)
d.text((90 + w_last + 18, 370), "팩트체크", font=f_h, fill=ORANGE)

f_sub = ImageFont.truetype(FM, 27)
d.text((92, 470), "업체명·개인정보는 가리고 보내셔도 됩니다 · 1장 무료 진단 리포트", font=f_sub, fill=(226, 232, 243))

# 하단 정보 바
d.rectangle([0, 540, W, H], fill=(15, 24, 44))
f_bar = ImageFont.truetype(FM, 24)
d.text((92, 570), "과다 청구 단가  ·  누락 공종 추가금  ·  계약서 독소조항", font=f_bar, fill=GOLD)
f_url = ImageFont.truetype(FR, 22)
url = "dante270.github.io/bareun-gyeonjeok"
d.text((W - 92 - d.textlength(url, font=f_url), 572), url, font=f_url, fill=(150, 162, 184))

img.save("/workspace/work/bareun-landing/assets/og.png", optimize=True)
print("saved og.png", img.size)
