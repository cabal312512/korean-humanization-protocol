"""
Generate a 1280x640 (2x supersampled) GitHub / Twitter Open Graph social preview
for Korean Humanization Protocol (v3.3) in a refined daylight archival-paper
editorial & Korean manuscript grid (원고지) drafting style.
"""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

# 2x supersampling for razor-sharp hairlines and crisp typography
S = 2
W, H = 1280 * S, 640 * S

REPO_ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = REPO_ROOT / "assets" / "social-preview.png"
FONT_DIR = Path("C:/Windows/Fonts")

# Archival Daylight Editorial Palette
PAPER = (252, 252, 251, 255)        # Crisp warm-white archival paper
INK = (18, 24, 38, 255)             # Deep charcoal-navy editorial ink
INK_SOFT = (51, 65, 85, 255)        # Secondary slate ink
MUTED = (100, 116, 139, 255)        # Technical caption gray
LINE_DARK = (71, 85, 105, 255)      # Corner L-brackets
LINE_MID = (196, 206, 218, 255)     # Main drafting hairlines
LINE_LIGHT = (224, 231, 238, 255)   # Subtle construction guides & inner grid
DOT_GRID = (218, 226, 235, 180)     # Faint paper micro-dots
RED = (208, 49, 52, 255)            # Editorial proofreader vermilion
RED_SOFT = (208, 49, 52, 95)        # Soft red guide / strikethrough tint
RED_FILL = (208, 49, 52, 16)        # Ultra-faint red highlight cell
TEAL_INK = (15, 118, 110, 255)      # Refined deep teal accent for verified pass


def load_font(name: str, size_1x: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_DIR / name), size_1x * S)


def is_hangul(ch: str) -> bool:
    code = ord(ch)
    return (0xAC00 <= code <= 0xD7A3) or (0x1100 <= code <= 0x11FF) or (0x3130 <= code <= 0x318F)


def draw_mixed_text(
    draw: ImageDraw.ImageDraw,
    pos: tuple[float, float],
    text: str,
    latin_font: ImageFont.FreeTypeFont,
    kr_font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int],
    kr_y_offset: int = 0,
) -> float:
    x, y = pos
    runs: list[tuple[bool, str]] = []
    for ch in text:
        kr = is_hangul(ch)
        if runs and runs[-1][0] == kr:
            runs[-1] = (kr, runs[-1][1] + ch)
        else:
            runs.append((kr, ch))

    cur_x = x
    for kr, seg in runs:
        f = kr_font if kr else latin_font
        dy = kr_y_offset * S if kr else 0
        draw.text((cur_x, y + dy), seg, font=f, fill=fill)
        bbox = draw.textbbox((0, 0), seg, font=f)
        cur_x += bbox[2] - bbox[0]
    return cur_x - x


def draw_dashed_line(
    draw: ImageDraw.ImageDraw,
    p0: tuple[int, int],
    p1: tuple[int, int],
    fill: tuple[int, int, int, int],
    dash: int = 5,
    gap: int = 5,
    width: int = 1,
) -> None:
    x0, y0 = p0
    x1, y1 = p1
    dash_s = dash * S
    gap_s = gap * S
    step = dash_s + gap_s
    if x0 == x1:
        y_start, y_end = min(y0, y1), max(y0, y1)
        for y in range(y_start, y_end, step):
            draw.line([(x0, y), (x0, min(y + dash_s, y_end))], fill=fill, width=width)
    else:
        x_start, x_end = min(x0, x1), max(x0, x1)
        for x in range(x_start, x_end, step):
            draw.line([(x, y0), (min(x + dash_s, x_end), y0)], fill=fill, width=width)


def draw_crosshair(
    draw: ImageDraw.ImageDraw,
    cx: int,
    cy: int,
    arm: int = 6,
    color: tuple[int, int, int, int] = (148, 163, 184, 255),
    red_center: bool = False,
) -> None:
    a = arm * S
    draw.line([(cx - a, cy), (cx + a, cy)], fill=color, width=1 * S)
    draw.line([(cx, cy - a), (cx, cy + a)], fill=color, width=1 * S)
    if red_center:
        r = 2 * S
        draw.rectangle((cx - r, cy - r, cx + r, cy + r), fill=RED)


def draw_reg_box(draw: ImageDraw.ImageDraw, cx: int, cy: int) -> None:
    """Tiny precision registration square with vermilion center dot (editorial print mark)."""
    b = 5 * S
    draw.rectangle((cx - b, cy - b, cx + b, cy + b), outline=LINE_MID, width=1 * S)
    d = 1 * S
    draw.rectangle((cx - d, cy - d, cx + d, cy + d), fill=RED)


def alpha_rect(
    base: Image.Image,
    box: tuple[int, int, int, int],
    fill: tuple[int, int, int, int],
    outline: tuple[int, int, int, int] | None = None,
    width: int = 1,
) -> None:
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).rectangle(box, fill=fill, outline=outline, width=width)
    base.alpha_composite(layer)


def main() -> None:
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGBA", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # =========================================================================
    # 1. ARCHIVAL DRAFTING FRAME, RULER TICKS & REGISTRATION MARKS
    # =========================================================================
    ox0, oy0 = 56 * S, 46 * S
    ox1, oy1 = W - 56 * S, H - 46 * S

    # Subtle micro-dot matrix strictly inside the inner drafting sheet
    ix0, iy0 = ox0 + 18 * S, oy0 + 18 * S
    ix1, iy1 = ox1 - 18 * S, oy1 - 18 * S
    dot_step = 18 * S
    for gx in range(ix0 + dot_step, ix1, dot_step):
        for gy in range(iy0 + dot_step, iy1, dot_step):
            draw.ellipse((gx - 1, gy - 1, gx + 1, gy + 1), fill=DOT_GRID)

    # Outer & inner crisp hairline borders
    draw.rectangle((ox0, oy0, ox1, oy1), outline=LINE_MID, width=1 * S)
    draw.rectangle((ix0, iy0, ix1, iy1), outline=LINE_LIGHT, width=1 * S)

    # Precision ruler tick marks along top and bottom border strips
    major_step = 72 * S
    minor_step = 12 * S
    for x in range(ox0 + minor_step, ox1, minor_step):
        is_major = ((x - ox0) % major_step) == 0
        t_len = 14 * S if is_major else 5 * S
        t_col = (148, 163, 184, 255) if is_major else LINE_LIGHT
        draw.line([(x, oy0), (x, oy0 + t_len)], fill=t_col, width=1 * S)
        draw.line([(x, oy1 - t_len), (x, oy1)], fill=t_col, width=1 * S)

    # Subtle side ruler ticks (left & right)
    for y in range(oy0 + minor_step * 2, oy1, minor_step * 2):
        is_major = ((y - oy0) % (minor_step * 8)) == 0
        t_len = 10 * S if is_major else 4 * S
        t_col = (168, 179, 194, 255) if is_major else LINE_LIGHT
        draw.line([(ox0, y), (ox0 + t_len, y)], fill=t_col, width=1 * S)
        draw.line([(ox1 - t_len, y), (ox1, y)], fill=t_col, width=1 * S)

    # Corner dark-slate L-brackets (exact architectural drafting precision)
    L = 24 * S
    lw = 2 * S
    # Top-left
    draw.line([(ox0, oy0), (ox0 + L, oy0)], fill=LINE_DARK, width=lw)
    draw.line([(ox0, oy0), (ox0, oy0 + L)], fill=LINE_DARK, width=lw)
    # Bottom-left
    draw.line([(ox0, oy1), (ox0 + L, oy1)], fill=LINE_DARK, width=lw)
    draw.line([(ox0, oy1), (ox0, oy1 - L)], fill=LINE_DARK, width=lw)
    # Top-right
    draw.line([(ox1, oy0), (ox1 - L, oy0)], fill=LINE_DARK, width=lw)
    draw.line([(ox1, oy0), (ox1, oy0 + L)], fill=LINE_DARK, width=lw)
    # Bottom-right
    draw.line([(ox1, oy1), (ox1 - L, oy1)], fill=LINE_DARK, width=lw)
    draw.line([(ox1, oy1), (ox1, oy1 - L)], fill=LINE_DARK, width=lw)

    # Outer crop marks & vermilion registration marks (inspired by print sheets)
    crop = 22 * S
    gap_c = 10 * S
    # Top-left crop + reg box
    draw.line([(ox0 - gap_c - crop, oy0), (ox0 - gap_c, oy0)], fill=(148, 163, 184, 255), width=1 * S)
    draw.line([(ox0, oy0 - gap_c - crop), (ox0, oy0 - gap_c)], fill=(148, 163, 184, 255), width=1 * S)
    draw_reg_box(draw, ox0 - 16 * S, oy0 - 16 * S)
    # Bottom-left crop + reg box
    draw.line([(ox0 - gap_c - crop, oy1), (ox0 - gap_c, oy1)], fill=(148, 163, 184, 255), width=1 * S)
    draw.line([(ox0, oy1 + gap_c), (ox0, oy1 + gap_c + crop)], fill=(148, 163, 184, 255), width=1 * S)
    draw_reg_box(draw, ox0 - 16 * S, oy1 + 16 * S)
    # Top-right & bottom-right vermilion crosshairs on frame intersection
    draw_crosshair(draw, ox1 - 38 * S, oy0, arm=16, color=LINE_DARK, red_center=True)
    draw_crosshair(draw, ox1 - 38 * S, oy1, arm=16, color=LINE_DARK, red_center=True)

    # Fonts
    f_mono_sm = load_font("consola.ttf", 11)
    f_mono_b = load_font("consolab.ttf", 11)
    f_kr_sm = load_font("malgun.ttf", 11)
    f_kr_b = load_font("malgunbd.ttf", 11)
    f_title = load_font("segoeuib.ttf", 58)
    f_sub = load_font("segoeui.ttf", 17)
    f_kpi_num = load_font("segoeuib.ttf", 24)
    f_kpi_sub = load_font("segoeui.ttf", 12)
    f_wongoji = load_font("malgunbd.ttf", 30)
    f_wongoji_lt = load_font("malgun.ttf", 30)

    # =========================================================================
    # 2. LEFT EDITORIAL ZONE: SWISS-ARCHITECTURAL TYPOGRAPHY
    # =========================================================================
    lx = 108 * S
    col_split_x = 736 * S

    # Subtle vertical dashed column divider with top/bottom crosshairs
    draw_dashed_line(draw, (col_split_x, iy0 + 18 * S), (col_split_x, iy1 - 18 * S), LINE_LIGHT, dash=4, gap=5)
    draw_crosshair(draw, col_split_x, iy0 + 18 * S, arm=5, color=LINE_MID)
    draw_crosshair(draw, col_split_x, iy1 - 18 * S, arm=5, color=LINE_MID)

    # Top specimen eyebrow
    ey_y = 102 * S
    draw.rectangle((lx, ey_y + 3 * S, lx + 7 * S, ey_y + 10 * S), fill=RED)
    draw_mixed_text(
        draw,
        (lx + 16 * S, ey_y),
        "SPECIFICATION  v3.3  ·  159 LINES  ·  한글 맞춤법 제47항",
        f_mono_b,
        f_kr_b,
        MUTED,
        kr_y_offset=-1,
    )

    # Typographic construction guides behind hero title (subtle editorial lines)
    ty = 148 * S
    line_step = 64 * S
    t_right = col_split_x - 38 * S
    for guide_y in (ty + 10 * S, ty + line_step + 10 * S, ty + line_step * 2 + 10 * S, ty + line_step * 3 - 4 * S):
        draw.line([(lx - 14 * S, guide_y), (t_right, guide_y)], fill=(235, 240, 245, 255), width=1 * S)
    # Left & right vertical dashed cap guides for the title block
    draw_dashed_line(draw, (lx - 14 * S, ty - 8 * S), (lx - 14 * S, ty + line_step * 3 + 10 * S), LINE_LIGHT, dash=4, gap=4)
    draw_crosshair(draw, lx - 14 * S, ty + 10 * S, arm=5, color=LINE_MID)
    draw_crosshair(draw, lx - 14 * S, ty + line_step * 3 - 4 * S, arm=5, color=LINE_MID)

    # Hero Title (crisp dark archival ink + surgical vermilion accent period)
    draw.text((lx, ty), "Korean", font=f_title, fill=INK)
    draw.text((lx, ty + line_step), "Humanization", font=f_title, fill=INK)
    p_text = "Protocol"
    draw.text((lx, ty + line_step * 2), p_text, font=f_title, fill=INK)
    pw = draw.textlength(p_text, font=f_title)
    draw.text((lx + pw + 2 * S, ty + line_step * 2), ".", font=f_title, fill=RED)

    # Editorial Subtitle
    sub_y = 368 * S
    draw.text(
        (lx, sub_y),
        "Empirically verified Korean stylometry & discourse architecture",
        font=f_sub,
        fill=INK_SOFT,
    )
    draw.text(
        (lx, sub_y + 26 * S),
        "for authentic, low-detectability prose across five genres.",
        font=f_sub,
        fill=MUTED,
    )

    # Minimal Architectural Metrics Strip (NO heavy boxes — pure editorial hairlines)
    rule_y = 446 * S
    draw.line([(lx, rule_y), (t_right, rule_y)], fill=LINE_MID, width=1 * S)
    draw_crosshair(draw, lx, rule_y, arm=4, color=LINE_DARK)

    metrics = [
        (("89% → ", "0%"), "Scribbr AI · A1/A2/B1", RED),
        (("8 / 8", ""), "Daum Spellcheck · 제47항", INK),
        (("4 Models", ""), "Claude · Gemini · DeepSeek", INK),
    ]
    col_w = (t_right - lx) // 3
    for i, ((p1, p2), lbl, col_accent) in enumerate(metrics):
        mx = lx + i * col_w
        if i > 0:
            draw.line([(mx - 14 * S, rule_y + 14 * S), (mx - 14 * S, rule_y + 72 * S)], fill=LINE_LIGHT, width=1 * S)
        my = rule_y + 18 * S
        if p2:
            draw.text((mx, my), p1, font=f_kpi_num, fill=MUTED)
            w1 = draw.textlength(p1, font=f_kpi_num)
            draw.text((mx + w1, my), p2, font=f_kpi_num, fill=col_accent)
        else:
            draw.text((mx, my), p1, font=f_kpi_num, fill=col_accent)

        draw_mixed_text(
            draw,
            (mx, my + 36 * S),
            lbl,
            f_kpi_sub,
            f_kr_sm,
            MUTED,
            kr_y_offset=1,
        )

    # Bottom minimal repo signature
    draw.text(
        (lx, iy1 - 30 * S),
        "github.com/cabal312512/korean-humanization-protocol",
        font=f_mono_sm,
        fill=(148, 163, 184, 255),
    )

    # =========================================================================
    # 3. RIGHT CREATIVE CENTERPIECE: KOREAN WONGOJI (원고지) PROOFING BLUEPRINT
    # =========================================================================
    # A clean 6-column x 4-row traditional Korean manuscript grid (원고지) with
    # double row gutters, precision dimension callouts, and vermilion proofreader marks.
    gx0 = col_split_x + 44 * S
    gy0 = 132 * S
    cols = 6
    rows = 4
    cell = 64 * S
    gutter = 18 * S
    grid_w = cols * cell
    grid_h = rows * cell + (rows - 1) * gutter

    # Header above manuscript grid
    draw.text((gx0, 102 * S), "MANUSCRIPT PROOF  ·  원고지 교정", font=f_mono_b, fill=MUTED) if False else None
    draw_mixed_text(
        draw,
        (gx0, 102 * S),
        "MANUSCRIPT PROOF  ·  원고지 교정",
        f_mono_b,
        f_kr_b,
        MUTED,
        kr_y_offset=-1,
    )

    # Subtle outer double-border around the manuscript block
    pad_g = 10 * S
    draw.rectangle((gx0 - pad_g, gy0 - pad_g, gx0 + grid_w + pad_g, gy0 + grid_h + pad_g), outline=LINE_MID, width=1 * S)
    draw_crosshair(draw, gx0 - pad_g, gy0 - pad_g, arm=5, color=LINE_DARK)
    draw_crosshair(draw, gx0 + grid_w + pad_g, gy0 - pad_g, arm=5, color=LINE_DARK)
    draw_crosshair(draw, gx0 - pad_g, gy0 + grid_h + pad_g, arm=5, color=LINE_DARK)
    draw_crosshair(draw, gx0 + grid_w + pad_g, gy0 + grid_h + pad_g, arm=5, color=LINE_DARK)

    # Manuscript contents (6 chars per row x 4 rows):
    # Row 0 (AI cliché struck through in editorial red): 그 러 나 , 결 론
    # Row 1 (제47항 verified spacing with red caret):   읽 어 [space] 보 니 ·
    # Row 2 (Authentic Korean human cadence):           문 장 의 결 이 살
    # Row 3 (Authentic Korean human cadence):           아 숨 쉬 는 한 글
    grid_chars = [
        ["그", "러", "나", ",", "결", "론"],
        ["읽", "어", "", "보", "니", ""],
        ["문", "장", "의", "결", "이", "살"],
        ["아", "숨", "쉬", "는", "한", "글"],
    ]

    for r in range(rows):
        ry0 = gy0 + r * (cell + gutter)
        ry1 = ry0 + cell

        # Subtle highlight tint on Row 0 (struck AI cliché) and Row 1 space cell (제47항)
        if r == 0:
            alpha_rect(img, (gx0, ry0, gx0 + grid_w, ry1), fill=RED_FILL)
            draw = ImageDraw.Draw(img)

        # Row outer rectangle
        draw.rectangle((gx0, ry0, gx0 + grid_w, ry1), outline=LINE_MID, width=1 * S)

        for c in range(cols):
            cx0 = gx0 + c * cell
            cx1 = cx0 + cell
            if c > 0:
                draw.line([(cx0, ry0), (cx0, ry1)], fill=LINE_MID, width=1 * S)

            # Subtle internal drafting crosshair inside each wongoji square
            mcx = (cx0 + cx1) // 2
            mcy = (ry0 + ry1) // 2
            draw_dashed_line(draw, (mcx, ry0 + 6 * S), (mcx, ry1 - 6 * S), (236, 241, 246, 255), dash=3, gap=4)
            draw_dashed_line(draw, (cx0 + 6 * S, mcy), (cx1 - 6 * S, mcy), (236, 241, 246, 255), dash=3, gap=4)

            ch = grid_chars[r][c]
            if ch:
                if r == 0:
                    f_use = f_wongoji_lt
                    col_use = (148, 163, 184, 255)
                elif r == 1:
                    f_use = f_wongoji
                    col_use = INK_SOFT
                else:
                    f_use = f_wongoji
                    col_use = INK if not (r == 3 and c >= 4) else TEAL_INK

                bbox = draw.textbbox((0, 0), ch, font=f_use)
                tw = bbox[2] - bbox[0]
                th = bbox[3] - bbox[1]
                tx = cx0 + (cell - tw) / 2 - bbox[0]
                ty_c = ry0 + (cell - th) / 2 - bbox[1]
                draw.text((tx, ty_c), ch, font=f_use, fill=col_use)

        # Row-specific editorial proofreading marks
        if r == 0:
            # Crisp double-hairline vermilion editorial strikethrough across AI cliché row
            mid_r0 = (ry0 + ry1) // 2
            draw.line([(gx0 + 10 * S, mid_r0 - 3 * S), (gx0 + grid_w - 10 * S, mid_r0 - 3 * S)], fill=RED, width=2 * S)
            draw.line([(gx0 + 10 * S, mid_r0 + 3 * S), (gx0 + grid_w - 10 * S, mid_r0 + 3 * S)], fill=RED_SOFT, width=1 * S)
            # Tiny right-margin proofreader tag inside gutter below row 0
            tag0 = "× CALQUE PURGED"
            tw0 = draw.textlength(tag0, font=f_mono_b)
            draw.text((gx0 + grid_w - tw0, ry1 + 3 * S), tag0, font=f_mono_b, fill=RED)

        elif r == 1:
            # Proofreader's spacing caret (∨) inside empty cell c=2 between 읽어 and 보니 (제47항)
            sp_cx = gx0 + 2 * cell + cell // 2
            sp_cy = (ry0 + ry1) // 2
            v_w = 10 * S
            v_h = 11 * S
            draw.line([(sp_cx - v_w, sp_cy - v_h // 2), (sp_cx, sp_cy + v_h // 2)], fill=RED, width=2 * S)
            draw.line([(sp_cx, sp_cy + v_h // 2), (sp_cx + v_w, sp_cy - v_h // 2)], fill=RED, width=2 * S)
            # Subtle circle mark in empty cell c=5 showing natural breathing pause
            p_cx = gx0 + 5 * cell + cell // 2
            draw.ellipse((p_cx - 3 * S, sp_cy - 3 * S, p_cx + 3 * S, sp_cy + 3 * S), outline=LINE_MID, width=1 * S)
            # Gutter note under row 1 (ASCII-safe; vector caret is already drawn above)
            draw_mixed_text(
                draw,
                (gx0 + 2 * cell - 6 * S, ry1 + 3 * S),
                "제47항 SPACING",
                f_mono_b,
                f_kr_b,
                RED,
                kr_y_offset=-1,
            )

    # Architectural dimension line beneath the manuscript grid
    dim_y = gy0 + grid_h + 28 * S
    draw.line([(gx0, dim_y), (gx0 + grid_w, dim_y)], fill=LINE_MID, width=1 * S)
    draw.line([(gx0, dim_y - 5 * S), (gx0, dim_y + 5 * S)], fill=LINE_DARK, width=1 * S)
    draw.line([(gx0 + grid_w, dim_y - 5 * S), (gx0 + grid_w, dim_y + 5 * S)], fill=LINE_DARK, width=1 * S)
    dim_lbl = "  BURSTINESS  15ch ↔ 75ch  ·  TeXray 13/100  "
    dw = int(draw.textlength(dim_lbl, font=f_mono_sm))
    dm_x = gx0 + (grid_w - dw) // 2
    draw.rectangle((dm_x, dim_y - 8 * S, dm_x + dw, dim_y + 8 * S), fill=PAPER)
    draw.text((dm_x, dim_y - 6 * S), dim_lbl, font=f_mono_sm, fill=MUTED)

    # Bottom clean genre index (no boxes — crisp Swiss editorial typography)
    genre_y = iy1 - 30 * S
    genres = "A1 Book   ·   A2 Acad   ·   B1 CV   ·   B2 Email   ·   C Blog"
    gw = draw.textlength(genres, font=f_mono_b)
    draw.text((gx0 + (grid_w - gw) / 2, genre_y), genres, font=f_mono_b, fill=INK_SOFT)

    # Downsample 2x -> 1x (1280x640) cleanly
    final = img.convert("RGB").resize((1280, 640), Image.Resampling.LANCZOS)
    final.save(OUT_PATH, format="PNG", optimize=True)
    print(f"Saved: {OUT_PATH} ({final.size[0]}x{final.size[1]})")


if __name__ == "__main__":
    main()
