"""수정원고_작업본.md의 내용을 코칭능력개발지 원본 한글 양식(.hwp)에 옮긴다.

사용: python3 build_hwp.py <양식.hwp> <수정원고_작업본.md> <출력.hwp>

양식 파일(2차재심본_사후값수정.hwp)의 쪽 설정, 2단 편집, 글꼴, 문단 모양, 표 테두리, 머리말, 각주를
그대로 쓰고 글자와 표 칸만 바꾼다. 【 】 칸은 양식에 있던 빨간 글자 모양으로 표시한다.
줄 나눔 정보(PARA_LINE_SEG)는 지우므로 한글이 파일을 열 때 다시 계산한다.
"""
import re
import struct
import sys
import zlib
import olefile

SRC, MD, OUT = sys.argv[1:4]
PH, PT, PCS, PLS, CTRL, LIST, TABLE = 66, 67, 68, 69, 71, 72, 77


# ------------------------------------------------------------------ 레코드 읽기·쓰기
def parse(d):
    i, out = 0, []
    while i < len(d):
        h = struct.unpack_from("<I", d, i)[0]
        i += 4
        size = h >> 20
        if size == 0xFFF:
            size = struct.unpack_from("<I", d, i)[0]
            i += 4
        out.append([h & 0x3FF, (h >> 10) & 0x3FF, d[i:i + size]])
        i += size
    return out


def dump(recs):
    b = bytearray()
    for t, l, r in recs:
        if len(r) < 0xFFF:
            b += struct.pack("<I", t | l << 10 | len(r) << 20)
        else:
            b += struct.pack("<II", t | l << 10 | 0xFFF << 20, len(r))
        b += r
    return bytes(b)


def shift(recs, d):
    return [[t, l + d, r] for t, l, r in recs]


# ------------------------------------------------------------------ 문단 만들기
def runs(text, base, red):
    """【 】로 묶인 부분만 red 글자 모양으로 나눈다."""
    out, pos = [], 0
    for m in re.finditer(r"【[^】]*】", text):
        if m.start() > pos or not out and m.start() > 0:
            out.append((pos, base))
        out.append((m.start(), red))
        pos = m.end()
    if pos < len(text) or not out:
        out.append((pos, base))
    return out


def para(text, ps, st, cs, red=None, level=0, last=False, br=0, shapes=None, ctrl=None):
    """ctrl: 문단 끝에 붙는 표 레코드 묶음 목록(개체마다 8글자짜리 제어 문자를 넣는다)."""
    assert all(ord(c) < 0x10000 for c in text)
    body = text.encode("utf-16-le")
    n = len(body) // 2
    mask = 0
    for c in text:
        if ord(c) < 32:
            mask |= 1 << ord(c)
    for _ in ctrl or []:
        body += struct.pack("<H", 11) + b" lbt" + bytes(8) + struct.pack("<H", 11)
        n += 8
        mask |= 1 << 11
    body += struct.pack("<H", 13)
    n += 1
    sh = shapes or runs(text, cs, red if red is not None else cs)
    recs = [[PH, level, struct.pack("<IIHBBHHHIH", n | (0x80000000 if last else 0), mask, ps, st, br, len(sh), 0, 0, 0, 0)]]
    if n > 1:
        recs.append([PT, level + 1, body])
    recs.append([PCS, level + 1, b"".join(struct.pack("<II", a, b) for a, b in sh)])
    for c in ctrl or []:
        recs += shift(c, level + 1)
    return recs


UID = [0x5B000000]


def tbl_ctrl(base, w, h, page_y=None):
    """표 개체 공통 속성: 크기와 고유 번호를 바꾼다. page_y가 있으면 쪽 위쪽 기준으로 놓는다."""
    r = bytearray(base)
    UID[0] += 1
    struct.pack_into("<II", r, 16, w, h)
    struct.pack_into("<I", r, 36, UID[0])
    if page_y is not None:
        a = struct.unpack_from("<I", r, 4)[0]
        a = a & ~(0x18 | 0xE0 | 0x300 | 0x1C00) | 1 << 3 | 1 << 8
        struct.pack_into("<Iii", r, 4, a, page_y, 0)
    return bytes(r)


def cell(tpl, col, row, span, w, h, bf, paras, margin=None):
    """tpl: 양식의 칸 머리 레코드. paras: 문단 레코드 묶음 목록(level 1 기준)."""
    r = bytearray(tpl)
    struct.pack_into("<H", r, 0, len(paras))
    struct.pack_into("<HHHHII", r, 8, col, row, span, 1, w, h)
    if margin is not None:
        struct.pack_into("<HHHH", r, 24, margin, margin, 141, 141)
    struct.pack_into("<H", r, 32, bf)
    struct.pack_into("<I", r, 34, w)
    out = [[LIST, 1, bytes(r)]]
    for p in paras:
        out += p
    return out


ole = olefile.OleFileIO(SRC)
R = parse(zlib.decompress(ole.openstream("BodyText/Section0").read(), -15))
T = [list(x) for x in R]                    # 양식 원본(번호로 참조)


def subtree(i):
    j = i + 1
    while j < len(T) and T[j][1] > T[i][1]:
        j += 1
    return T[i:j]


def text_of(rec):
    return rec[2].decode("utf-16-le", "replace")


def find(txt, start=0):
    for k in range(start, len(T)):
        if T[k][0] == PT and txt in text_of(T[k]):
            return k
    raise SystemExit(f"양식에서 찾지 못함: {txt}")


# ------------------------------------------------------------------ 한 단 너비 표(양식 표 1 모양)
I1 = find("<표 1> 연구대상의 일반적 특성", 100)
C1 = I1
while T[C1][0] != CTRL:
    C1 -= 1
TB1 = next(k for k in range(C1, len(T)) if T[k][0] == TABLE)
CELL1 = T[TB1 + 1][2]
COLW = 22760


def small_table(caption, widths, rows, lines=None):
    assert sum(widths) == COLW, (caption, sum(widths))
    nr, nc = len(rows), len(widths)
    hs = [1500 * (lines or [1] * nr)[k] + 500 for k in range(nr)]
    out = [[CTRL, 0, tbl_ctrl(T[C1][2], COLW, sum(hs) + 2300)]]
    cap = bytearray(T[C1 + 1][2])
    struct.pack_into("<H", cap, 0, 1)
    out.append([LIST, 1, bytes(cap)])
    out += para(caption, 8, 44, 13, 79, level=1, last=True)
    tb = struct.unpack_from("<I", T[TB1][2])[0]
    old_nr = struct.unpack_from("<H", T[TB1][2], 4)[0]
    tail = T[TB1][2][18 + 2 * old_nr:]
    out.append([TABLE, 1, struct.pack("<IHHHHHHH", tb, nr, nc, 0, 100, 100, 141, 141) + struct.pack("<H", nc) * nr + tail])
    for r, row in enumerate(rows):
        for c, t in enumerate(row):
            if r == 0:
                bf = 13
            elif r == nr - 1:
                bf = 11 if c == 0 else 17
            elif r == 1:
                bf = 14
            else:
                bf = 15 if c == 0 else 16
            ps = [para(x, 64, 43, 9, 83, level=1, last=k == t.count("\n")) for k, x in enumerate(t.split("\n"))]
            out += cell(CELL1, c, r, 1, widths[c], hs[r], bf, ps, margin=100)
    return out


# ------------------------------------------------------------------ 두 단 너비 표(양식 표 3·4에 dz, ηp² 열 추가)
W = [5900, 6350, 6350, 4700, 4000, 3400, 4700, 4863, 4000, 3700]
MAP = [0, 1, 2, 3, 4, 4, 5, 6, 7, 7]        # 새 열 → 모양을 가져올 양식의 열


def wide_table(ci, texts, notes, page_y, extra=0, height=0):
    """ci: 양식 표 개체 번호. texts[(행, 새 열)] = 칸 글자."""
    sub = subtree(ci)
    base = sub[0][1]
    sub = shift(sub, -base)
    k = next(i for i, x in enumerate(sub) if x[0] == TABLE)
    nr, nc = struct.unpack_from("<HH", sub[k][2], 4)
    w = W[:]
    w[0] += extra
    cells = {}
    i = k + 1
    while i < len(sub):
        j = i + 1
        while j < len(sub) and not (sub[j][0] == LIST and sub[j][1] == 1):
            j += 1
        c, r, cs = struct.unpack_from("<HHH", sub[i][2], 8)
        ph = next(x for x in sub[i:j] if x[0] == PH)[2]
        sh = next(x for x in sub[i:j] if x[0] == PCS)[2]
        cells[(r, c)] = (sub[i][2], cs, struct.unpack_from("<HB", ph, 8), struct.unpack_from("<I", sh, 4)[0])
        i = j
    out, counts = [], []
    for r in range(nr):
        cnt, c = 0, 0
        while c < len(MAP):
            src = MAP[c]
            while (r, src) not in cells:
                src -= 1
            head, cs, (ps, st), ch = cells[(r, src)]
            span = {8: 10, 3: 3}.get(cs, 1)
            t = texts.get((r, c), "")
            black = {77: 66, 83: 9}.get(ch, ch)
            bf = struct.unpack_from("<H", head, 32)[0]
            if MAP[c] == 7 and c == 8 and nr == 6:          # 양식 표 3은 오른쪽 끝 열 테두리가 따로 있음
                bf = struct.unpack_from("<H", cells[(r, 6)][0], 32)[0] if (r, 6) in cells else bf
            if r == nr - 1:
                paras = [para(x, 65 if nr == 6 else 8, 0, 9, 83, level=1, last=q == len(notes) - 1) for q, x in enumerate(notes)]
            else:
                paras = [para(t, ps, st, black, 77, level=1, last=True)]
            h = struct.unpack_from("<I", head, 20)[0]
            out += cell(head, c, r, span, sum(w[c:c + span]), h, bf, paras, margin=141)
            cnt += 1
            c += span
        counts.append(cnt)
    tb = sub[k][2]
    tail = tb[18 + 2 * nr:]
    head = [[CTRL, 0, tbl_ctrl(sub[0][2], sum(w), height, page_y)]]
    if k > 1:                                                # 캡션이 있는 표
        head.append(sub[1])
        head += para(texts["caption"], 8, 0, 13, 79, level=1, last=True)
    head.append([TABLE, 1, tb[:4] + struct.pack("<HHHHHHH", nr, 10, 0, 141, 141, 141, 141) + b"".join(struct.pack("<H", x) for x in counts) + tail])
    return head + out


# ------------------------------------------------------------------ 원고 읽기
blocks = []
for line in open(MD, encoding="utf-8").read().split("---", 2)[2].split("\n"):
    line = line.rstrip()
    if line:
        blocks.append(line)
title = re.search(r'^title: "(.*)"', open(MD, encoding="utf-8").read(), re.M).group(1)
clean = lambda s: s.replace("**", "")
sec = {}
cur = None
for b in blocks:
    if b.startswith("# "):
        cur = b[2:]
        sec[cur] = []
    elif cur:
        sec[cur].append(b)

BLANK = "【 】"


def md_table(lines):
    rows = [[c.strip() for c in l.strip("|").split("|")] for l in lines]
    return [r for r in rows if not all(set(c) <= set("-") and c for c in r)]


# ------------------------------------------------------------------ 본문 조립
body = []


def blank(ps=38, st=0, cs=13, force=False):
    """빈 문단. 바로 앞이 이미 빈 문단이면 겹쳐 넣지 않는다."""
    k = len(body) - 1
    while k >= 0 and not (body[k][0] == PH and body[k][1] == 0):
        k -= 1
    if force or k < 0 or struct.unpack_from("<I", body[k][2])[0] & 0x7FFFFFFF != 1:
        body.extend(para("", ps, st, cs))


def chapter(t):
    blank(45, 19, 41, force=True)
    blank(45, 19, 41, force=True)
    body.extend(para(t, 6, 19, 8))
    blank(45, 19, 13)


def section(t):
    blank()
    body.extend(para(t, 3, 20, 41))
    blank()


def emit(lines, first_blank=False):
    i = 0
    while i < len(lines):
        b = lines[i]
        if b.startswith("### "):
            blank(8, 0, 42)
            body.extend(para(b[4:], 8, 0, 42))
            blank(8, 0, 42)
        elif b.startswith("## "):
            if b == "## 2. 낙상효능감의 변화" and wide["todo"]:
                wide["todo"] = False
                body.extend(para("", 49, 24, 55, br=4, ctrl=wide["tables"]))
            section(b[3:])
        elif b.startswith("> **<그림 1>"):
            blank()
            body.extend(para("", 8, 0, 13, ctrl=[small_table("<그림 1> 연구대상자 흐름도", [6760, 8000, 8000], [
                ["단계", "실험집단\n(2층 이용자)", "통제집단\n(4층 이용자)"],
                ["최초 참여", "15명", "15명"],
                ["탈락", "3명\n【사유·시점】", "1명\n【사유·시점】"],
                ["최종 분석", "12명", "14명"]], [2, 1, 2, 1])]))
            blank()
        elif re.match(r"^<표 \d> ", b):
            j = i + 1
            while lines[j].startswith("|"):
                j += 1
            rows, note = md_table(lines[i + 1:j]), lines[j]
            n = int(b[3])
            if n in (1, 3, 6):
                blank()
                name = lambda s: s.replace("(n=", "\n(n=")
                rows[0] = [name(c) for c in rows[0]]
                if n == 1:
                    ws, ln = [4760, 5900, 5900, 3100, 3100], [2, 1, 1, 1]
                elif n == 3:
                    ws, ln = [6160, 4500, 4500, 2600, 2500, 2500], [2] + [2] * 7
                else:
                    ws, ln = [5760, 3000, 3000, 3300, 2500, 2400, 2800], [3] + [2] * 7
                    rows[0] = ["변인", "조정\n평균\n실험", "조정\n평균\n통제", "F\n(1,23)", "p", "ηp²", "기울기\n동질성\np"]
                if n != 1:
                    for r in rows[1:]:
                        r[0] = r[0].replace("(", "\n(") if len(r[0]) < 13 else r[0]
                body.extend(para("", 8, 0, 13, ctrl=[small_table(b, ws, rows, ln)]))
                body.extend(para(note, 8, 0, 9, 83))
                blank()
            elif n == 2:
                blank()
                body.extend(program_table())
                blank()
            i = j                                          # 표 4·5는 wide에서 처리
        else:
            body.extend(para(clean(b), 38, 0, 13, 79))
        i += 1


def program_table():
    """양식 표 2를 그대로 쓴다(내용은 작업본과 같음). 세로 위치만 문단 안에서 유지."""
    k = find("<표 2> 루프밴드 운동 프로그램", 100)
    while T[k][0] != CTRL:
        k -= 1
    while not (T[k][0] == PH and T[k][1] == 0):
        k -= 1
    out = subtree(k)
    return [[t, l, r] for t, l, r in out]


lines_res = sec["Ⅲ. 결과"]
note4 = lines_res[lines_res.index("<표 4> 낙상효능감의 변화") + 1:]
note4 = next(x for x in note4 if not x.startswith("|"))
note5 = lines_res[lines_res.index("<표 5> SFT의 변화") + 1:]
note5 = next(x for x in note5 if not x.startswith("|"))
I3 = find("<표 3> 낙상효능감의 변화")
I4 = find("<표 4> SFT의 변화")


def ctrl_of(k):
    while not (T[k][0] == CTRL and T[k][2][:4] == b" lbt"):
        k -= 1
    return k


head = ["", "PRE", "POST", "t(Z)", "p", "dz", "", "F", "p", "ηp²"]


def fill(tx, r, label=None):
    """r행부터 Group / Time / G*T 세 행."""
    if label:
        tx[(r, 0)] = label
    for k, e in enumerate(("Group", "Time", "G*T")):
        tx[(r + k, 6)] = e
        for c in (7, 8, 9):
            tx[(r + k, c)] = BLANK
    for k, g in ((1, "실험집단"), (2, "통제집단")):
        tx[(r + k, 0)] = g
        for c in range(1, 6):
            tx[(r + k, c)] = BLANK


t4 = {"caption": "<표 4> 낙상효능감의 변화", (0, 0): "M±SD", **{(1, c): x for c, x in enumerate(head)}}
fill(t4, 2)
t5 = {(0, 0): "<표 5> SFT의 변화", (1, 0): "M±SD", **{(2, c): x for c, x in enumerate(head)}}
for k, x in enumerate(["의자 일어서기(회)", "팔 굽히기(회)", "등 뒤로 손잡기(cm)", "의자에 앉아 윗몸 앞으로 굽히기(cm)", "2분 제자리 걷기(회)", "2.44 m 갔다 오기(초)"]):
    fill(t5, 3 + 3 * k, x)
n_info = "실험집단 n=12, 통제집단 n=14. G*T: 집단×시기 상호작용 효과. "
wide = {"todo": True, "tables": [
    wide_table(ctrl_of(I3), t4, [n_info + note4], 0, height=11500),
    wide_table(ctrl_of(I4), t5, [n_info + note5], 15500, extra=48, height=33500)]}

# 첫 문단: 제목·저자·초록 표
first_end = len(subtree(0))
first = [list(x) for x in T[:first_end]]


def replace_para(recs, needle, text, cs, red, shapes=None):
    k = next(i for i, x in enumerate(recs) if x[0] == PT and needle in text_of(x))
    h = recs[k - 1][2]
    ps, st, br = struct.unpack_from("<HBB", h, 8)
    new = para(text, ps, st, cs, red, level=recs[k - 1][1], last=bool(struct.unpack_from("<I", h)[0] >> 31), br=br, shapes=shapes)
    j = k + 1
    while j < len(recs) and recs[j][1] >= recs[k][1] and recs[j][0] in (PCS, PLS, 70):
        j += 1
    recs[k - 1:j] = new


ab = [clean(x) for x in sec["국문초록"]]
replace_para(first, "코칭능력개발지 2022", " 코칭능력개발지 2026. 제00권, 제1호, pp ", 14, 14)
replace_para(first, "루프밴드 운동이 노인여성의 낙상효능감, SFT", title, 39, 39)
replace_para(first, "본 연구의 목적은", ab[0], 9, 83)
kw = ab[1].replace("주요어:", "주요어 :")
replace_para(first, "주요어 :", kw, 9, 83, shapes=[(0, 40), (4, 9)])
body.extend(first)
blank(45, 19, 42)

emit(sec["Ⅰ. 서론"])
chapter("Ⅱ. 연구방법")
emit(sec["Ⅱ. 연구방법"])
chapter("Ⅲ. 결과")
emit(sec["Ⅲ. 결과"])
blank()
# 논의 앞 문단에는 머리말이 붙어 있으므로 양식의 문단을 그대로 둔다
k = find("IV. 논의")
hd = k - 1
while not any(x[0] == CTRL and x[2][:4] == b"daeh" for x in subtree(hd)):
    hd -= 1
    while T[hd][1] != 0:
        hd -= 1
body.extend(subtree(hd))
body.extend(para("Ⅳ. 논의", 0, 0, 8))
blank(12, 0, 42)
emit(sec["Ⅳ. 논의"])
blank()
body.extend(para("Ⅴ. 결론 및 제언", 0, 46, 8))
blank()
emit(sec["Ⅴ. 결론 및 제언"])

# 참고문헌: 양식 문단을 그대로 쓰고, 뺄 것과 넣을 것만 처리(학술지명 강조 유지, 빨간 글자는 검정으로)
k = find("참고문헌") - 1
start = k
while T[start - 3][1] == 0 and T[start - 3][0] == PH:      # 앞의 빈 문단 두 개
    start -= 3
    if k - start >= 6:
        break
end = find("연구 참여자 세부역할") - 1
refs_md = sec["참고문헌"]
key = lambda s: re.sub(r"[\s.,:]", "", s)[:14]
BLACK = {80: 6, 81: 70, 94: 86}
i, old = start, {}
pre = []
while i < end:
    st_ = subtree(i)
    t = text_of(st_[1]) if st_[1][0] == PT else ""
    if re.search(r"\(\d{4}\)", t):
        sh = st_[2][2]
        pairs = [struct.unpack_from("<II", sh, q) for q in range(0, len(sh), 8)]
        old[key(t)] = (struct.unpack_from("<H", st_[0][2], 8)[0], t.rstrip("\r"), [(a, BLACK.get(b, b)) for a, b in pairs])
    elif not old:
        pre.extend(st_)
    else:
        post = st_
    i += len(st_)
body.extend(pre)
used = set()
for r in refs_md:
    kk = key(r)
    kor = bool(re.match(r"[가-힣]", r))
    if kk in old:
        ps, t, sh = old[kk]
        used.add(kk)
    else:
        ps, t = (69 if kor else 76), r
        m = re.search(r"\. ([^.]+?),? (\d{4}\(\d+\)|\d+\(\d+\)|2014)", re.sub(r"【.*】", "", r)[20:])
        sh = [(0, 6)]
        if m:
            a = 20 + m.start(1)
            sh += [(a, 70 if kor else 86), (a + len(m.group(1)), 6)]
        q = t.find("【")
        if q >= 0:
            sh.append((q, 80))
        print("새 참고문헌:", t[:40])
    body.extend(para(t, ps, 0, 6, 80, shapes=sh))
print("뺀 참고문헌:", [old[x][1][:30] for x in old if x not in used])
body.extend(post)

# 세부역할과 영문초록은 양식 그대로
tail_recs = [list(x) for x in T[end:]]
en = [clean(x) for x in sec["ABSTRACT"]]
replace_para(tail_recs, "Effects of Loop Band Exercise", en[0], 10, 10)
replace_para(tail_recs, "The purpose of this study", en[1], 76, 82)
words = en[2].replace("Key words:", "Key words:")
replace_para(tail_recs, "Key words", words, 76, 82, shapes=[(0, 48), (9, 47), (11, 76)])
replace_para(tail_recs, "논문투고일", "논문투고일 : 【    】년 【  】월 【  】일", 11, 11)
replace_para(tail_recs, "심  사  일", "심  사  일 : 20  년 00월 00일", 9, 9)
replace_para(tail_recs, "심사완료일", "심사완료일 : 20  년 00월 00일", 9, 9)
body.extend(tail_recs)

# 줄 나눔 정보 제거
out = []
for t, l, r in body:
    if t == PLS:
        continue
    if t == PH:
        r = bytearray(r)
        struct.pack_into("<H", r, 16, 0)
        r = bytes(r)
    out.append([t, l, r])
section0 = dump(out)


# ------------------------------------------------------------------ 복합 문서(OLE) 쓰기
def write_cfb(streams, clsid, path):
    """streams: {"폴더/이름": bytes}. 512바이트 섹터, 64바이트 미니 섹터."""
    ents = [["Root Entry", 5, None, None]]
    kids = {0: []}
    folder = {}
    for p, data in streams.items():
        parts = p.split("/")
        parent = 0
        if len(parts) == 2:
            if parts[0] not in folder:
                ents.append([parts[0], 1, None, b""])
                folder[parts[0]] = len(ents) - 1
                kids[0].append(len(ents) - 1)
                kids[len(ents) - 1] = []
            parent = folder[parts[0]]
        ents.append([parts[-1], 2, None, data])
        kids[parent].append(len(ents) - 1)
    FREE, EOC, FATS = 0xFFFFFFFF, 0xFFFFFFFE, 0xFFFFFFFD
    sectors, fat = [], []

    def put(data):
        if not data:
            return EOC
        s0 = len(sectors)
        for q in range(0, len(data), 512):
            sectors.append(data[q:q + 512].ljust(512, b"\0"))
            fat.append(len(sectors))
        fat[-1] = EOC
        return s0
    mini, mfat, start_, size = b"", [], {}, {}
    for i, (nm, ty, _, data) in enumerate(ents):
        if ty != 2:
            continue
        size[i] = len(data)
        if len(data) >= 4096:
            start_[i] = put(data)
        elif data:
            start_[i] = len(mfat)
            k = -(-len(data) // 64)
            mfat += [len(mfat) + q + 1 for q in range(k - 1)] + [EOC]
            mini += data.ljust(k * 64, b"\0")
        else:
            start_[i] = EOC
    start_[0], size[0] = put(mini), len(mini)
    mf = b"".join(struct.pack("<I", x) for x in mfat)
    mf = mf.ljust(-(-len(mf) // 512) * 512, b"\xff")
    mf0, mfn = put(mf), len(mf) // 512
    left, right, child, color = {}, {}, {}, {}

    def tree(lst, depth, maxd):
        if not lst:
            return FREE
        m = len(lst) // 2
        x = lst[m]
        color[x] = 0 if depth == maxd and maxd > 0 else 1
        left[x] = tree(lst[:m], depth + 1, maxd)
        right[x] = tree(lst[m + 1:], depth + 1, maxd)
        return x
    for p, lst in kids.items():
        lst.sort(key=lambda q: (len(ents[q][0]), ents[q][0].upper()))
        child[p] = tree(lst, 0, len(lst).bit_length() - 1)
    d = b""
    for i, (nm, ty, _, data) in enumerate(ents):
        n16 = nm.encode("utf-16-le")
        d += n16.ljust(64, b"\0") + struct.pack("<HBB", len(n16) + 2, ty, color.get(i, 1))
        d += struct.pack("<III", left.get(i, FREE), right.get(i, FREE), child.get(i, FREE))
        d += (clsid if i == 0 else bytes(16)) + bytes(4 + 16)
        d += struct.pack("<IQ", start_.get(i, 0), size.get(i, 0))
    while len(d) % 512:
        d += bytes(68) + struct.pack("<III", FREE, FREE, FREE) + bytes(48)
    dir0 = put(d)
    nf = 1
    while nf * 128 < len(sectors) + nf:
        nf += 1
    f0 = len(sectors)
    fat += [FATS] * nf
    fb = b"".join(struct.pack("<I", x) for x in fat).ljust(nf * 512, b"\xff")
    assert nf <= 109
    hdr = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + bytes(16) + struct.pack("<HHHHH", 0x3E, 3, 0xFFFE, 9, 6) + bytes(6)
    hdr += struct.pack("<IIIIIIIII", 0, nf, dir0, 0, 4096, mf0 if mfn else EOC, mfn, EOC, 0)
    hdr += b"".join(struct.pack("<I", f0 + q if q < nf else FREE) for q in range(109))
    with open(path, "wb") as f:
        f.write(hdr + b"".join(sectors) + fb)


def deflate(b):
    c = zlib.compressobj(9, zlib.DEFLATED, -15)
    return c.compress(b) + c.flush()


streams = {}
for e in ole.listdir():
    p = "/".join(e)
    if p == "PrvImage":                                     # 이전 원고의 미리보기 그림은 뺀다
        continue
    streams[p] = ole.openstream(e).read()
streams["BodyText/Section0"] = deflate(section0)
streams["PrvText"] = (title + "\r\n" + ab[0])[:1000].encode("utf-16-le")
write_cfb(streams, bytes(16), OUT)
print("saved", OUT, len(out), "records")
