
import math, os, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1350
FPS = 30
REG = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
BLD = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
_fc = {}
def font(size, bold=False):
    k = (size, bold)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(BLD if bold else REG, size, index=2)
    return _fc[k]

BOTS = [
  dict(name='work', lines=['处理本职工作上的', '任务、材料和沟通。'], log='处理本职工作上的任务、材料和沟通。', color=(95, 170, 90)),
  dict(name='内容运营', lines=['运营一个公众号和', '三个 X 账号', '选题、起草、排期', '发布前必须先确认'], log='运营一个公众号和三个 X 账号：选题、起草、排期，发布前必须先确认', color=(232, 120, 80)),
  dict(name='investment', lines=['协助整理投资信息、', '跟踪标的和', '做决策准备。'], log='协助整理投资信息、跟踪标的和做决策准备。', color=(210, 80, 80)),
  dict(name='读书圈', lines=['整理「老齐的读书圈」', '做成独立资料库', '摘要、归档、检索', '只做只读整理'], log='整理「老齐的读书圈」资料库：摘要、归档、检索，只做只读整理', color=(150, 110, 70)),
  dict(name='learning', lines=['帮你备法考：', '每天 1–2 小时', '客观+主观一起备', '二战查漏补缺', '复习计划与刷题陪练'], log='帮你备法考：客观+主观一起备，二战查漏补缺，复习计划与刷题陪练', color=(130, 100, 210)),
  dict(name='G-bot实战营', lines=['陪你学 Grok Bot', '实战营，按课程', '节奏检查进度，', '帮你把作业落地。'], log='陪你学 Grok Bot 实战营，按课程节奏检查进度并帮你把作业落地。', color=(110, 120, 135)),
  dict(name='资料整理员', lines=['把分散的资料', '归类、摘要，整理成', '你能直接用的材料。'], log='把分散的资料归类、摘要，整理成你能直接用的材料。', color=(60, 160, 140)),
  dict(name='信用卡管理', lines=['管理多张信用卡：', '跟踪账单日、还款日、', '应还金额，提醒到期', '还款，按账期建议', '该用哪张卡。'], log='管理多张信用卡：跟踪账单日、还款日、应还金额，提醒到期还款，按账期建议该用哪张卡。', color=(60, 120, 200)),
  dict(name='life', lines=['打理个人生活里的', '琐事、习惯和', '家庭安排。'], log='打理个人生活里的琐事、习惯和家庭安排。', color=(70, 150, 215)),
  dict(name='children', lines=['协助处理与孩子', '相关的日常事务、', '学习和安排。'], log='协助处理与孩子相关的日常事务、学习和安排。', color=(215, 165, 40)),
  dict(name='我的电脑', lines=['处理电脑上的文件、', '设置和使用问题。'], log='处理电脑上的文件、设置和使用问题。', color=(120, 120, 120)),
  dict(name='手机整理', lines=['整理手机里的应用、', '文件和资料。'], log='整理手机里的应用、文件和资料。', color=(90, 140, 190)),
  dict(name='X上优秀的人', lines=['寻找并整理 X 上', '值得关注的', '优秀的人。'], log='寻找并整理 X 上值得关注的优秀的人。', color=(200, 170, 50)),
  dict(name='New Bot', lines=['处理杂事'], log='处理杂事', color=(160, 160, 160)),
]
N = len(BOTS)

INK = (38, 40, 44)
MUTED = (140, 142, 146)
PAPER = (243, 241, 234)

def lerp(a, b, t): return a + (b - a) * t
def mix(c1, c2, t): return tuple(int(round(lerp(a, b, t))) for a, b in zip(c1, c2))
def ease(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)

def tw(d, text, f):
    return d.textlength(text, font=f)

# ---------- background (static) ----------
def make_bg():
    img = Image.new('RGB', (W, H), PAPER)
    rnd = random.Random(7)
    px = img.load()
    for _ in range(60000):
        x = rnd.randrange(W); y = rnd.randrange(H)
        v = rnd.randint(-6, 5)
        r, g, b = px[x, y]
        px[x, y] = (max(0, r + v), max(0, g + v), max(0, b + v))
    d = ImageDraw.Draw(img)
    for x in range(0, W, 36):
        d.line([(x, 0), (x, H)], fill=(236, 234, 227), width=1)
    for y in range(0, H, 36):
        d.line([(0, y), (W, y)], fill=(236, 234, 227), width=1)
    return img
BG = make_bg()

def eyes(d, cx, cy, r, fill=(20, 20, 22)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)
    ew, eh = r * 0.20, r * 0.36
    for ex in (cx - r * 0.30, cx + r * 0.30):
        d.ellipse([ex - ew, cy - eh - r*0.05, ex + ew, cy + eh - r*0.05], fill=(255, 255, 255))

def rrect(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)

# ---------- layout ----------
SIDE = (20, 110, 222, 812)
CX, CY = 648, 462
RX, RY = 304, 236
LOG = (250, 826, 1060, 900)
CARD_TOP = 914
CARD_H = 158
CARD_GAP = 8
CARD_W = (1040 - 6 * CARD_GAP) / 7
STRIP = (20, 1244, 1060, 1306)

def node_pos(i):
    a = -math.pi / 2 + i * 2 * math.pi / N   # screen angle, clockwise from top
    return CX + RX * math.cos(a), CY + RY * math.sin(a), a

# timing
INTRO = 1.2
SLOT = 1.7
SWEEP = 0.45
OUTRO = 2.2
TOTAL = INTRO + N * SLOT + OUTRO

def active_state(t):
    """returns (index or None, blend progress toward it, prev index)"""
    if t < INTRO:
        return None, 0.0, None
    if t >= INTRO + N * SLOT:
        return None, 0.0, None
    k = (t - INTRO) / SLOT
    i = int(k)
    frac = (k - i) * SLOT
    p = ease(frac / SWEEP)
    return i, p, (i - 1 if i > 0 else None)

def draw_static_panels(img):
    d = ImageDraw.Draw(img, 'RGBA')
    # header
    rrect(d, (20, 16, 1060, 72), 16, fill=(252, 251, 248, 235))
    eyes(d, 56, 44, 19)
    d.text((88, 44), 'Grok Bot', font=font(30, True), fill=INK, anchor='lm')
    d.text((1036, 44), '15 个 Bot · 1 个总调度 + 14 个分工', font=font(20), fill=(110, 112, 116), anchor='rm')
    # tabs
    rrect(d, (20, 82, 1060, 102 + 0), 0, fill=None)
    d.rectangle((20, 82, 1060, 104), fill=(232, 230, 222, 255))
    rrect(d, (30, 84, 118, 102), 8, fill=(255, 255, 255, 255))
    d.text((74, 93), '关系图', font=font(17, True), fill=INK, anchor='mm')
    d.text((134, 93), 'Bot 清单', font=font(17), fill=(120, 122, 126), anchor='lm')
    # side panel
    rrect(d, SIDE, 16, fill=(250, 249, 245, 200))
    d.text((36, 128), '关联 Bot · 14 个', font=font(15), fill=(160, 162, 166), anchor='lm')
    # graph panel hint rings drawn dynamically
    return d

def draw_frame(t):
    img = BG.copy()
    d = draw_static_panels(img)
    act, p, prev = active_state(t)
    outro = t >= INTRO + N * SLOT

    # highlight strength per bot
    hl = [0.0] * N
    if act is not None:
        hl[act] = p
        if prev is not None:
            hl[prev] = 1 - p

    # ---- graph background rings + dots ----
    ring = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    for s in (1.0, 0.72, 0.46):
        rd.ellipse([CX - RX * 1.16 * s, CY - RY * 1.16 * s, CX + RX * 1.16 * s, CY + RY * 1.16 * s], outline=(222, 220, 212, 255), width=2)
    img.paste(ring, (0, 0), ring)
    d = ImageDraw.Draw(img, 'RGBA')
    rnd = random.Random(3)
    for j in range(90):
        a = rnd.random() * 2 * math.pi
        rr = 0.5 + rnd.random() * 0.62
        x = CX + RX * 1.12 * rr * math.cos(a); y = CY + RY * 1.12 * rr * math.sin(a)
        if math.hypot((x - CX) / RX, (y - CY) / RY) < 0.42:
            continue
        col = rnd.choice([(120, 170, 230), (150, 200, 140), (230, 170, 120), (200, 160, 220), (170, 170, 170)])
        tw_ = 0.5 + 0.5 * math.sin(t * 1.5 + j)
        r = 2.5 + 1.5 * rnd.random()
        d.ellipse([x - r, y - r, x + r, y + r], fill=col + (int(90 + 80 * tw_),))

    # ---- wedge ----
    if act is not None:
        _, _, a_to = node_pos(act)
        if prev is None:
            a_from = a_to - 2 * math.pi / N
        else:
            _, _, a_from = node_pos(prev)
        a = a_from + (a_to - a_from) * p
        half = math.pi / N * 0.95
        col = BOTS[act]['color']
        if prev is not None:
            col = mix(BOTS[prev]['color'], BOTS[act]['color'], p)
        wl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        wd = ImageDraw.Draw(wl)
        pts = [(CX, CY)]
        steps = 24
        for s in range(steps + 1):
            aa = a - half + 2 * half * s / steps
            pts.append((CX + RX * 1.02 * math.cos(aa), CY + RY * 1.02 * math.sin(aa)))
        wd.polygon(pts, fill=col + (95,))
        wd.line([pts[-1], (CX, CY)], fill=col + (200,), width=3)
        img.paste(wl, (0, 0), wl)
        d = ImageDraw.Draw(img, 'RGBA')

    # ---- spokes ----
    for i in range(N):
        x, y, a = node_pos(i)
        col = BOTS[i]['color']
        base = (205, 203, 196)
        c = mix(base, col, hl[i])
        d.line([(CX + 78 * math.cos(a), CY + 78 * math.sin(a)), (x, y)], fill=c + (255,), width=2 if hl[i] < 0.5 else 4)

    # ---- nodes + labels ----
    for i in range(N):
        x, y, a = node_pos(i)
        col = BOTS[i]['color']
        h = hl[i]
        r = 15 + 5 * h
        if h > 0.01:
            gr = r + 8 + 4 * h
            d.ellipse([x - gr, y - gr, x + gr, y + gr], fill=col + (int(60 * h),))
        d.ellipse([x - r, y - r, x + r, y + r], fill=mix((255, 255, 255), col, 0.25 + 0.75 * h), outline=col, width=3)
        d.text((x, y + 1), str(i + 1).zfill(2), font=font(13, True), fill=(255, 255, 255) if h > 0.5 else mix(col, INK, 0.3), anchor='mm')
        # label pill outside
        name = BOTS[i]['name']
        f = font(20, True)
        wlab = tw(d, name, f) + 22
        ca, sa = math.cos(a), math.sin(a)
        lx = CX + (RX + 34) * ca
        ly = CY + (RY + 30) * sa
        if ca > 0.35:
            bx0 = lx; 
        elif ca < -0.35:
            bx0 = lx - wlab
        else:
            bx0 = lx - wlab / 2
        if sa < -0.35 and abs(ca) <= 0.35:
            by0 = ly - 32
        elif sa > 0.35 and abs(ca) <= 0.35:
            by0 = ly
        else:
            by0 = ly - 16
        if bx0 + wlab > 1066:
            bx0 = min(x + 26, 1066 - wlab)
            by0 = y + 24
        box = [bx0, by0, bx0 + wlab, by0 + 32]
        fill = mix((255, 255, 255), col, 0.18 * h)
        d.rounded_rectangle(box, radius=8, fill=fill + (240,), outline=mix((225, 223, 216), col, h), width=2 if h > 0.3 else 1)
        d.text((bx0 + wlab / 2, by0 + 16), name, font=f, fill=mix(INK, col, 0.6 * h) if h < 0.5 else mix(INK, col, 0.7), anchor='mm')

    # ---- center ----
    pulse = 0.5 + 0.5 * math.sin(t * 2.2)
    for rr, al in ((112, 60), (92, 90)):
        d.ellipse([CX - rr, CY - rr * 0.92, CX + rr, CY + rr * 0.92], outline=(215, 213, 206, al + int(40 * pulse)), width=2)
    d.ellipse([CX - 72, CY - 72, CX + 72, CY + 72], fill=(255, 255, 255, 255), outline=(225, 223, 216), width=2)
    eyes(d, CX, CY - 10, 44)
    d.text((CX, CY + 50), '总调度', font=font(26, True), fill=INK, anchor='mm')
    d.rounded_rectangle([CX - 62, CY + 70, CX + 62, CY + 96], radius=13, fill=(255, 255, 255, 240), outline=(225, 223, 216))
    d.text((CX, CY + 83), 'Grok Bot', font=font(19, True), fill=(60, 62, 66), anchor='mm')

    # ---- sidebar ----
    top = 150
    rowh = 46
    for i, b in enumerate(BOTS):
        y0 = top + i * rowh
        h = hl[i]
        if h > 0.01:
            d.rounded_rectangle([28, y0, 214, y0 + rowh - 4], radius=10, fill=mix((250, 249, 245), b['color'], 0.16 * h) + (255,), outline=mix((250, 249, 245), b['color'], h), width=2)
        d.ellipse([40, y0 + 14, 52, y0 + 26], fill=b['color'])
        d.text((60, y0 + 20), b['name'], font=font(18, True), fill=mix(INK, b['color'], 0.5 * h), anchor='lm')

    # ---- log bar ----
    d.rounded_rectangle(LOG, radius=14, fill=(30, 33, 40, 255))
    if act is None and not outro:
        d.text((272, 844), '总调度', font=font(15), fill=(150, 155, 165), anchor='lm')
        d.text((272, 876), 'Grok Bot · 接到任务后交给对应的 Bot', font=font(24, True), fill=(235, 236, 240), anchor='lm')
    elif outro:
        d.text((272, 844), '我的 Bot 一览', font=font(15), fill=(150, 155, 165), anchor='lm')
        d.text((272, 876), '1 个总调度 Grok Bot + 14 个 Bot', font=font(24, True), fill=(235, 236, 240), anchor='lm')
    else:
        b = BOTS[act]
        show = act if p > 0.5 or prev is None else prev
        b = BOTS[show]
        d.text((272, 844), f'当前 Bot  {show + 1:02d} / {N:02d}', font=font(15), fill=(150, 155, 165), anchor='lm')
        duty = b['log']
        d.text((272, 876), b['name'], font=font(24, True), fill=mix(b['color'], (255, 255, 255), 0.35), anchor='lm')
        xn = 272 + tw(d, b['name'], font(24, True)) + 16
        size = 21
        while size > 14 and xn + tw(d, '→ ' + duty, font(size)) > 1044:
            size -= 1
        d.text((xn, 876), '→ ' + duty, font=font(size), fill=(225, 226, 230), anchor='lm')

    # ---- cards ----
    for i, b in enumerate(BOTS):
        row, col = divmod(i, 7)
        x0 = 20 + col * (CARD_W + CARD_GAP)
        y0 = CARD_TOP + row * (CARD_H + CARD_GAP)
        h = hl[i]
        if h > 0.01:
            gl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            gd = ImageDraw.Draw(gl)
            gd.rounded_rectangle([x0 - 3, y0 - 3, x0 + CARD_W + 3, y0 + CARD_H + 3], radius=14, outline=b['color'] + (int(150 * h),), width=6)
            gl = gl.filter(ImageFilter.GaussianBlur(5))
            img.paste(gl, (0, 0), gl)
            d = ImageDraw.Draw(img, 'RGBA')
        fill = mix((252, 251, 248), b['color'], 0.10 * h)
        d.rounded_rectangle([x0, y0, x0 + CARD_W, y0 + CARD_H], radius=12, fill=fill + (245,), outline=mix((226, 224, 217), b['color'], h), width=3 if h > 0.3 else 1)
        d.ellipse([x0 + 10, y0 + 12, x0 + 30, y0 + 32], fill=b['color'])
        d.text((x0 + 20, y0 + 22), str(i + 1), font=font(11, True), fill=(255, 255, 255), anchor='mm')
        d.text((x0 + 36, y0 + 22), b['name'], font=font(17, True), fill=mix(INK, b['color'], 0.6 * h), anchor='lm')
        yy = y0 + 50
        for ln in b['lines']:
            d.text((x0 + 10, yy), ln, font=font(12), fill=(95, 97, 102), anchor='lm')
            yy += 20

    # ---- bottom strip ----
    d.rounded_rectangle(STRIP, radius=14, fill=(250, 249, 245, 230))
    d.text((36, 1275), '14 个 Bot', font=font(15), fill=(140, 142, 146), anchor='lm')
    sx0, sx1 = 120, 1044
    span = sx1 - sx0
    step = 66
    off = (t * 40) % (step * N)
    for rep in range(3):
        for i, b in enumerate(BOTS):
            x = sx0 + 20 + i * step + rep * step * N - off
            if x < sx0 - 30 or x > sx1 + 30:
                continue
            h = hl[i]
            r = 17 + 3 * h
            # clip fade near edges
            fade = min(1.0, max(0.0, (x - sx0) / 30), max(0.0, (sx1 - x) / 30))
            if fade <= 0: continue
            d.ellipse([x - r, y0_ := 1275 - r, x + r, 1275 + r], fill=mix((235, 233, 226), b['color'], 0.55 + 0.45 * h))
            d.text((x, 1275), str(i + 1).zfill(2), font=font(13, True), fill=(255, 255, 255), anchor='mm')

    # ---- footer ----
    d.text((W / 2, 1328), '你来定，Bot 负责协助', font=font(20), fill=(110, 112, 120), anchor='mm')
    return img

if __name__ == '__main__':
    out = sys.argv[1]
    times = [float(x) for x in sys.argv[2:]]
    for tt in times:
        draw_frame(tt).save(os.path.join(out, f'still_{tt:.2f}.png'))
    print('TOTAL', TOTAL)
