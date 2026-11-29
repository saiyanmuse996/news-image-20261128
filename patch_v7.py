# patch_v7.py —— 在仓库目录运行：python3 patch_v7.py
# 读 gen.py，做 5 处精确替换（每处 assert count==1），写回。只改视觉执行，不动事实文字。
import io

P = "gen.py"
src = io.open(P, encoding="utf-8").read()

def rep(old, new, tag):
    global src
    n = src.count(old)
    assert n == 1, f"[{tag}] old string count = {n} (need exactly 1)"
    src = src.replace(old, new)

# ---------------------------------------------------------------- 1
# waffle：22 格单行 -> 2 行 x 11 列二维方格阵，整行铺满 hero 宽度
rep(
'''    # 22 squares in 1 row (KMT 11 blue, Indep 1 grey, DPP 10 green)
    sq_cols = [KMT_BLUE] * 11 + [INDEP_GREY] * 1 + [DPP_GREEN] * 10
    sq_w, sq_h, sq_gx = 15, 11, 4
    for idx_sq, scol in enumerate(sq_cols):
        sx = rx0 + idx_sq * (sq_w + sq_gx)
        draw.rectangle([sx, cy, sx + sq_w, cy + sq_h], fill=scol)
    cy += sq_h + 2
''',
'''    # 22 squares as a 2-row x 11-col waffle grid (KMT 11 blue, Indep 1 grey, DPP 10 green)
    sq_cols = [KMT_BLUE] * 11 + [INDEP_GREY] * 1 + [DPP_GREEN] * 10
    wf_cols, wf_gx, wf_gy, sq_h = 11, 4, 2, 9
    wf_cw = (rw - (wf_cols - 1) * wf_gx) / wf_cols
    for idx_sq, scol in enumerate(sq_cols):
        wf_r, wf_c = divmod(idx_sq, wf_cols)
        sx = int(round(rx0 + wf_c * (wf_cw + wf_gx)))
        sx2 = int(round(rx0 + wf_c * (wf_cw + wf_gx) + wf_cw)) - 1
        sy = cy + wf_r * (sq_h + wf_gy)
        draw.rectangle([sx, sy, sx2, sy + sq_h - 1], fill=scol)
    cy += 2 * sq_h + wf_gy + 2
''', "waffle")

# ---------------------------------------------------------------- 2
# hero 横幅 145 -> 125px：给大标题 + 2 行 waffle 腾出竖向空间（构图仍是满宽）
rep(
'''    ill_w, ill_total_h = 588, 145
''',
'''    ill_w, ill_total_h = 588, 125
''', "hero_banner_h")

# ---------------------------------------------------------------- 3
# hero 标题：18pt -> 在"保持单行"前提下取最大字号（最高 23），行距随字号
rep(
'''    f_hhead = fonts.get("bold", 18)
    h_lines = wrap_balanced(draw, hero_card["headline"], f_hhead, rw, prefer_two=False)
    assert len(h_lines) <= 2, f"Hero headline wrapped to {len(h_lines)} lines"
    for hl in h_lines:
        draw.text((rx0, cy), hl, font=f_hhead, fill=INK)
        cy += 18
    cy += 2
''',
'''    h_size = 18
    for _sz in (23, 22, 21, 20, 19, 18):
        _f = fonts.get("bold", _sz)
        if len(wrap_balanced(draw, hero_card["headline"], _f, rw, prefer_two=False)) <= 1:
            h_size = _sz
            break
    f_hhead = fonts.get("bold", h_size)
    h_lines = wrap_balanced(draw, hero_card["headline"], f_hhead, rw, prefer_two=False)
    assert len(h_lines) <= 2, f"Hero headline wrapped to {len(h_lines)} lines"
    for hl in h_lines:
        draw.text((rx0, cy), hl, font=f_hhead, fill=INK)
        cy += h_size
    cy += 3
''', "hero_headline")

# hero 导语：8.8pt -> 最大 10pt（保证 <=2 行），行距 11
rep(
'''    f_hdeck = fonts.get("reg", 8.8)
    d_lines = wrap_balanced(draw, hero_card["deck"], f_hdeck, rw, prefer_two=False)
    assert len(d_lines) <= 2, f"Hero deck wrapped to {len(d_lines)} lines"
    for dl in d_lines:
        draw.text((rx0, cy), dl, font=f_hdeck, fill=INK_BODY)
        cy += 10
    cy += 2
''',
'''    hd_size = 8.8
    for _sz in (10, 9.6, 9.2, 8.8):
        _f = fonts.get("reg", _sz)
        if len(wrap_balanced(draw, hero_card["deck"], _f, rw, prefer_two=False)) <= 2:
            hd_size = _sz
            break
    f_hdeck = fonts.get("reg", hd_size)
    d_lines = wrap_balanced(draw, hero_card["deck"], f_hdeck, rw, prefer_two=False)
    assert len(d_lines) <= 2, f"Hero deck wrapped to {len(d_lines)} lines"
    for dl in d_lines:
        draw.text((rx0, cy), dl, font=f_hdeck, fill=INK_BODY)
        cy += 11
    cy += 2
''', "hero_deck")

# ---------------------------------------------------------------- 4
# 卡片插画条 72 -> 56px
rep(
'''    ill_strip_h = 72
''',
'''    ill_strip_h = 56
''', "card_strip_h")

# 卡片字号：腾出的 16px 还给文字。所有卡片统一取"全部卡片都不超行/不溢出"的最大字号
rep(
'''    f_chead = fonts.get("bold", 13)
    f_cdeck = fonts.get("reg", 8.8)
    f_cwhy_b = fonts.get("bold", 8)
    f_cwhy_r = fonts.get("reg", 8.2)
''',
'''    _tw_max = card_w - 14
    ch_size = 13
    for _sz in (15, 14.5, 14, 13.5, 13):
        _f = fonts.get("bold", _sz)
        if all(len(wrap_balanced(draw, _c["headline"], _f, _tw_max, prefer_two=True)) <= 2
               for _c in PICTURE_CARDS[1:]):
            ch_size = _sz
            break
    cd_size = 8.8
    for _sz in (10, 9.6, 9.2, 8.8):
        _f = fonts.get("reg", _sz)
        if all(len(wrap_balanced(draw, _c["deck"], _f, _tw_max, prefer_two=True)) <= 2
               for _c in PICTURE_CARDS[1:]):
            cd_size = _sz
            break
    cw_b, cw_r = 8, 8.2
    for _b, _r in ((8.8, 9.0), (8.5, 8.7), (8.2, 8.4), (8, 8.2)):
        _fb = fonts.get("bold", _b)
        _fr = fonts.get("reg", _r)
        _wl = text_w(draw, "WHY IT MATTERS ", _fb)
        if all(_wl + text_w(draw, _c["why"], _fr) <= _tw_max for _c in PICTURE_CARDS[1:]):
            cw_b, cw_r = _b, _r
            break
    chead_step = int(ch_size) + 1
    cdeck_step = cd_size + 1.2
    cwhy_step = cw_r + 1.5
    f_chead = fonts.get("bold", ch_size)
    f_cdeck = fonts.get("reg", cd_size)
    f_cwhy_b = fonts.get("bold", cw_b)
    f_cwhy_r = fonts.get("reg", cw_r)
''', "card_fonts")

rep(
'''        hl_step = 13 if len(hl_lines) <= 2 else 11
''',
'''        hl_step = chead_step if len(hl_lines) <= 2 else chead_step - 2
''', "card_head_step")

rep(
'''            draw.text((tx0, ty), dl, font=f_cdeck, fill=INK_BODY)
            ty += 9.5
''',
'''            draw.text((tx0, ty), dl, font=f_cdeck, fill=INK_BODY)
            ty += cdeck_step
''', "card_deck_step")

rep(
'''        draw.text((tx0 + wm_w, ty), card["why"], font=f_cwhy_r, fill=INK)
        ty += 9.5
''',
'''        draw.text((tx0 + wm_w, ty), card["why"], font=f_cwhy_r, fill=INK)
        ty += cwhy_step
''', "card_why_step")

io.open(P, "w", encoding="utf-8", newline="").write(src)
print("gen.py patched OK")
