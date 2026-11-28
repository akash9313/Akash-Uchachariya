#!/usr/bin/env python3
"""SpamAdapt A2 poster generator.
Outputs: poster.html (editable source), architecture.svg, performance_chart.svg,
size_chart.svg, decision_flow.svg  (all vector, standalone)
All numbers are taken from the SpamAdapt research paper."""
import html
import os
import subprocess
import webbrowser
import tempfile
import os
import subprocess
import webbrowser

NAVY = "#0f2b4f"; TEAL = "#127f86"; TEAL_L = "#e3f3f4"
GREY = "#f1f4f8"; BLUE = "#2f6fb3"; GREEN = "#2e8b5e"; AMBER = "#d9822b"; RED = "#c0392b"
INK = "#1b2a3a"; MUTED = "#55657a"
FONT = "Inter, Poppins, sans-serif"


def svg_wrap(w, h, body, bg=None):
    bgrect = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'font-family="{FONT}">{bgrect}{body}</svg>')


def esc(s):
    return html.escape(s, quote=False)


def text(x, y, s, size=16, weight=400, fill=INK, anchor="start", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" {extra}>{esc(s)}</text>'


# ------------------------------------------------------------------ architecture
def box(x, y, w, h, title, lines, fill, stroke, tsize=19, lsize=16, tcolor=NAVY, dash=False):
    d = ' stroke-dasharray="7 5"' if dash else ""
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="2.5"{d}/>']
    n = len(lines)
    block = tsize + 8 + n * (lsize + 6)
    cy = y + (h - block) / 2 + tsize
    out.append(text(x + w / 2, cy, title, tsize, 700, tcolor, "middle"))
    for i, ln in enumerate(lines):
        out.append(text(x + w / 2, cy + 10 + (i + 1) * (lsize + 6) - 4, ln, lsize, 500, INK, "middle"))
    return "".join(out)


def arrow(x1, y1, x2, y2, color=NAVY, dash=False):
    d = ' stroke-dasharray="8 6"' if dash else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="3"{d} marker-end="url(#ah)"/>'


def architecture():
    b = ['<defs><marker id="ah" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto">'
         f'<path d="M0,0 L10,5 L0,10 z" fill="{NAVY}"/></marker></defs>']
    # lanes
    b.append(f'<rect x="0" y="0" width="1499" height="265" rx="20" fill="#eaf5f6" stroke="{TEAL}" stroke-width="2" stroke-dasharray="3 0"/>')
    b.append(f'<rect x="20" y="14" width="330" height="34" rx="17" fill="{TEAL}"/>')
    b.append(text(185, 38, "TRAINING PIPELINE (offline)", 17, 700, "#fff", "middle"))
    b.append(f'<rect x="0" y="320" width="1499" height="250" rx="20" fill="#eef2fa" stroke="{BLUE}" stroke-width="2"/>')
    b.append(f'<rect x="20" y="334" width="500" height="34" rx="17" fill="{BLUE}"/>')
    b.append(text(270, 358, "INFERENCE PIPELINE (one selected checkpoint)", 17, 700, "#fff", "middle"))

    # training row
    y, h = 66, 166
    b.append(box(24, y, 230, h, "SMS Datasets", ["UCI: 5,160 unique", "+140 domain msgs", "(lora_v3 only)"], "#fff", TEAL))
    b.append(arrow(256, y + h / 2, 290, y + h / 2))
    b.append(box(292, y, 230, h, "Data Preparation", ["Deduplication", "Stratified 70/15/15", "WordPiece, max 128"], "#fff", TEAL))
    b.append(arrow(524, y + h / 2, 558, y + h / 2))
    b.append(box(560, y, 230, h, "Pretrained BERT", ["bert-base-uncased", "L=12 · H=768 · A=12", "+ classification head"], "#fff", TEAL))
    b.append(arrow(792, y + h / 2, 826, y + h / 2))
    # three configurations
    cfg = [("Full Fine-Tuning", "all 109,483,778 params", NAVY, "#e5ebf5"),
           ("LoRA · r=8, α=16", "Wq, Wv · 296,450 trainable", TEAL, "#e1f3f4"),
           ("DoRA · magnitude + direction", "314,882 trainable", GREEN, "#e4f4ec")]
    for i, (t, s, c, f) in enumerate(cfg):
        yy = y + i * 58
        b.append(f'<rect x="828" y="{yy}" width="320" height="50" rx="12" fill="{f}" stroke="{c}" stroke-width="2.5"/>')
        b.append(text(988, yy + 22, t, 17, 700, c, "middle"))
        b.append(text(988, yy + 42, s, 15, 500, INK, "middle"))
        b.append(arrow(1150, yy + 25, 1186, yy + 25, c))
    b.append(text(988, y - 8, "one configuration per training run", 14, 600, MUTED, "middle"))
    b.append(box(1188, y, 288, h, "Trained Checkpoint", ["BERT + head / adapter", "Full FT 418.35 MB", "LoRA 1.82 · DoRA 1.90 MB"], "#fff", NAVY))

    # deploy connector
    b.append(f'<path d="M1332,232 L1332,296 L525,296 L525,368" fill="none" stroke="{NAVY}" stroke-width="3" stroke-dasharray="8 6" marker-end="url(#ah)"/>')
    b.append(text(930, 288, "load the selected checkpoint for deployment", 15, 600, NAVY, "middle"))

    # inference row
    y, h = 378, 144
    cy = y + h / 2
    b.append(box(24, y, 130, h, "SMS Input", ["raw", "message"], "#fff", BLUE))
    b.append(arrow(156, cy, 188, cy))
    b.append(box(190, y, 165, h, "WordPiece", ["Tokenization", "T ≤ 128"], "#fff", BLUE))
    b.append(arrow(357, cy, 389, cy))
    # BERT + adaptation
    b.append(f'<rect x="391" y="{y}" width="290" height="{h}" rx="14" fill="#fff" stroke="{BLUE}" stroke-width="2.5"/>')
    b.append(text(536, y + 28, "BERT-base-uncased", 19, 700, NAVY, "middle"))
    b.append(text(536, y + 50, "12 layers · H=768 · 12 heads", 15, 500, INK, "middle"))
    b.append(f'<rect x="407" y="{y + 62}" width="258" height="72" rx="10" fill="#fdf1e3" stroke="{AMBER}" stroke-width="2.5" stroke-dasharray="7 5"/>')
    b.append(text(536, y + 86, "Fine-Tuning / Adaptation", 16, 700, AMBER, "middle"))
    b.append(text(536, y + 106, "Full FT  |  LoRA  |  DoRA", 16, 600, INK, "middle"))
    b.append(text(536, y + 125, "(pick ONE, not chained)", 14, 500, MUTED, "middle"))
    b.append(arrow(683, cy, 715, cy))
    b.append(box(717, y, 190, h, "Classification Head", ["[CLS] hidden state", "dropout 0.1 → linear"], "#fff", BLUE))
    b.append(arrow(909, cy, 941, cy))
    b.append(box(943, y, 160, h, "Sigmoid Score", ["P(SPAM) = σ(z)", "range 0 – 1"], "#fff", BLUE))
    b.append(arrow(1105, cy, 1137, cy))
    b.append(box(1139, y, 170, h, "Three-Tier", ["Decision", "D(P)"], "#fff", BLUE))
    # outputs
    outs = [("HAM", GREEN), ("REVIEW", AMBER), ("SPAM", RED)]
    for i, (t, c) in enumerate(outs):
        yy = y + i * 50
        b.append(f'<rect x="1346" y="{yy}" width="130" height="44" rx="22" fill="{c}"/>')
        b.append(text(1411, yy + 29, t, 20, 700, "#fff", "middle"))
        b.append(arrow(1311, cy, 1344, yy + 22, c))
    b.append(text(749, 553, "At inference only ONE selected checkpoint (Full FT, LoRA or DoRA) is loaded; the three methods are never run in sequence.", 16, 600, NAVY, "middle"))
    return svg_wrap(1499, 580, "".join(b))


# ------------------------------------------------------------------ perf chart
def perf_chart(W=711, H=400):
    models = ["Full FT v2", "LoRA v2", "DoRA v2", "LoRA v3"]
    uci = [98.58, 98.06, 98.06, 97.03]
    ext = [87.73, 76.82, 77.73, 83.18]
    L, R, T, B = 66, 12, 56, 52
    pw, ph = W - L - R, H - T - B
    lo, hi = 50, 100
    yv = lambda v: T + ph * (1 - (v - lo) / (hi - lo))
    b = []
    for t in range(50, 101, 10):
        b.append(f'<line x1="{L}" y1="{yv(t)}" x2="{W - R}" y2="{yv(t)}" stroke="#d5dde8" stroke-width="1.5"/>')
        b.append(text(L - 8, yv(t) + 5, f"{t}", 15, 500, MUTED, "end"))
    b.append(f'<text transform="translate(18 {T + ph / 2}) rotate(-90)" font-size="15" font-weight="600" fill="{MUTED}" text-anchor="middle">Accuracy (%) – axis starts at 50</text>')
    gw = pw / 4
    bw = gw * 0.32
    for i, m in enumerate(models):
        cx = L + gw * (i + 0.5)
        for j, (v, c) in enumerate(((uci[i], BLUE), (ext[i], AMBER))):
            x = cx - bw - 2 + j * (bw + 4)
            b.append(f'<rect x="{x:.1f}" y="{yv(v):.1f}" width="{bw:.1f}" height="{yv(lo) - yv(v):.1f}" rx="3" fill="{c}"/>')
            b.append(text(x + bw / 2, yv(v) - 6, f"{v:.2f}", 14, 700, INK, "middle"))
        b.append(text(cx, H - 22, m, 17, 700, NAVY, "middle"))
    b.append(f'<line x1="{L}" y1="{yv(lo)}" x2="{W - R}" y2="{yv(lo)}" stroke="{INK}" stroke-width="2"/>')
    # legend
    b.append(f'<rect x="{L}" y="10" width="18" height="18" rx="3" fill="{BLUE}"/>')
    b.append(text(L + 26, 25, "UCI test accuracy (N = 774)", 16, 600, INK))
    b.append(f'<rect x="{L + 300}" y="10" width="18" height="18" rx="3" fill="{AMBER}"/>')
    b.append(text(L + 326, 25, "External accuracy (N = 220)", 16, 600, INK))
    return svg_wrap(W, H, "".join(b))


# ------------------------------------------------------------------ size chart (log)
def size_chart(W=711, H=330):
    import math
    items = [("Full FT v2", 418.35, NAVY), ("LoRA v2", 1.82, TEAL), ("DoRA v2", 1.90, GREEN)]
    L, R, T, B = 84, 12, 24, 48
    pw, ph = W - L - R, H - T - B
    lo, hi = -1, 3  # 0.1 .. 1000
    yv = lambda v: T + ph * (1 - (math.log10(v) - lo) / (hi - lo))
    b = []
    for t, lab in ((0.1, "0.1"), (1, "1"), (10, "10"), (100, "100"), (1000, "1000")):
        b.append(f'<line x1="{L}" y1="{yv(t)}" x2="{W - R}" y2="{yv(t)}" stroke="#d5dde8" stroke-width="1.5"/>')
        b.append(text(L - 8, yv(t) + 5, lab, 15, 500, MUTED, "end"))
    b.append(f'<text transform="translate(18 {T + ph / 2}) rotate(-90)" font-size="15" font-weight="600" fill="{MUTED}" text-anchor="middle">Checkpoint size (MB, log scale)</text>')
    gw = pw / 3
    bw = gw * 0.46
    base = yv(0.1)
    for i, (n, v, c) in enumerate(items):
        cx = L + gw * (i + 0.5)
        b.append(f'<rect x="{cx - bw / 2:.1f}" y="{yv(v):.1f}" width="{bw:.1f}" height="{base - yv(v):.1f}" rx="4" fill="{c}"/>')
        b.append(text(cx, yv(v) - 8, f"{v:.2f} MB", 17, 700, INK, "middle"))
        b.append(text(cx, H - 18, n, 17, 700, NAVY, "middle"))
    b.append(f'<line x1="{L}" y1="{base}" x2="{W - R}" y2="{base}" stroke="{INK}" stroke-width="2"/>')
    return svg_wrap(W, H, "".join(b))


# ------------------------------------------------------------------ decision flow
def decision_flow(W=711, H=250):
    b = ['<defs><marker id="ah2" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto">'
         f'<path d="M0,0 L10,5 L0,10 z" fill="{NAVY}"/></marker></defs>']
    b.append(f'<rect x="0" y="4" width="200" height="46" rx="10" fill="#fff" stroke="{BLUE}" stroke-width="2.5"/>')
    b.append(text(100, 34, "SMS → lora_v3", 18, 700, NAVY, "middle"))
    b.append(f'<line x1="202" y1="27" x2="262" y2="27" stroke="{NAVY}" stroke-width="3" marker-end="url(#ah2)"/>')
    b.append(f'<rect x="266" y="4" width="260" height="46" rx="10" fill="#fff" stroke="{BLUE}" stroke-width="2.5"/>')
    b.append(text(396, 34, "P(SPAM) = σ(z)  ∈ [0, 1]", 18, 700, NAVY, "middle"))
    b.append(f'<line x1="396" y1="52" x2="396" y2="94" stroke="{NAVY}" stroke-width="3" marker-end="url(#ah2)"/>')
    x0, x1 = 10, 701
    sx = lambda p: x0 + (x1 - x0) * p
    zones = [(0, 0.25, GREEN, "HAM", "P < 0.25"), (0.25, 0.75, AMBER, "REVIEW", "0.25 ≤ P < 0.75"), (0.75, 1.0, RED, "SPAM", "P ≥ 0.75")]
    for a, c_, col, name, rule in zones:
        b.append(f'<rect x="{sx(a):.1f}" y="100" width="{sx(c_) - sx(a):.1f}" height="64" fill="{col}"/>')
        b.append(text((sx(a) + sx(c_)) / 2, 128, name, 24, 700, "#fff", "middle"))
        b.append(text((sx(a) + sx(c_)) / 2, 152, rule, 16, 600, "#fff", "middle"))
    for p, lab in ((0, "0"), (0.25, "0.25"), (0.75, "0.75"), (1, "1.0")):
        anc = "start" if p == 0 else ("end" if p == 1 else "middle")
        b.append(f'<line x1="{sx(p):.1f}" y1="164" x2="{sx(p):.1f}" y2="174" stroke="{INK}" stroke-width="2"/>')
        b.append(text(sx(p), 194, lab, 16, 700, INK, anc))
    b.append(text(sx(0) , 234, "Legitimate: pass as normal", 15, 600, GREEN))
    b.append(text(sx(0.5), 234, "Uncertain: send to human review", 15, 600, AMBER, "middle"))
    b.append(text(sx(1), 234, "Scam: flagged as spam", 15, 600, RED, "end"))
    return svg_wrap(W, H, "".join(b))


ARCH = architecture()
PERF = perf_chart()
SIZE = size_chart()
FLOW = decision_flow()

open("architecture.svg", "w", encoding="utf-8").write(svg_wrap(1499, 580, "", None).replace("</svg>", "") .replace('font-family', 'font-family') and ARCH.replace('<svg ', '<svg style="background:#fff" ', 1))
open("performance_chart.svg", "w", encoding="utf-8").write(PERF.replace('<svg ', '<svg style="background:#fff" ', 1))
open("size_chart.svg", "w", encoding="utf-8").write(SIZE.replace('<svg ', '<svg style="background:#fff" ', 1))
open("decision_flow.svg", "w", encoding="utf-8").write(FLOW.replace('<svg ', '<svg style="background:#fff" ', 1))

# ------------------------------------------------------------------ poster HTML
def kpi(val, label, color=NAVY):
    return f'<div class="kpi"><div class="kv" style="color:{color}">{val}</div><div class="kl">{label}</div></div>'


def split_bar():
    W, H = 711, 92
    tot = 5160
    parts = [("Train 3,612", 3612, NAVY), ("Val 774", 774, TEAL), ("Test 774", 774, AMBER)]
    b, x = [], 0
    for n, v, c in parts:
        w = W * v / tot
        b.append(f'<rect x="{x:.1f}" y="30" width="{w:.1f}" height="34" fill="{c}"/>')
        b.append(text(x + w / 2, 54, n.split()[1] if n.startswith("Train") else n.split()[1], 18, 700, "#fff", "middle"))
        x += w
    b.append(text(0, 20, "Stratified split of the 5,160 unique UCI messages (70 / 15 / 15)", 16, 700, NAVY))
    b.append(text(W * 3612 / tot / 2, 86, "Train (70%)", 16, 600, NAVY, "middle"))
    b.append(text(W * (3612 + 387) / tot, 86, "Val (15%)", 16, 600, TEAL, "middle"))
    b.append(text(W * (3612 + 774 + 387) / tot, 86, "Test (15%)", 16, 600, AMBER, "middle", ))
    return svg_wrap(W, H, "".join(b))


SPLIT = split_bar()

REFS = [
    "[1] T. A. Almeida, J. M. G. Hidalgo, and A. Yamakami, “Contributions to the study of SMS spam filtering: New collection and results,” in Proc. 11th ACM Symp. Document Engineering (DocEng), 2011, pp. 259–262.",
    "[3] S. J. Delany, M. Buckley, and D. Greene, “SMS spam filtering: Methods and data,” IEEE Trans. Knowl. Data Eng., vol. 24, no. 8, pp. 1381–1398, 2012.",
    "[5] J. Devlin, M.-W. Chang, K. Lee, and K. Toutanova, “BERT: Pre-training of deep bidirectional transformers for language understanding,” in Proc. NAACL-HLT, 2019, pp. 4171–4186.",
    "[8] E. J. Hu et al., “LoRA: Low-rank adaptation of large language models,” in Proc. ICLR, 2022.",
    "[9] S.-Y. Liu, C.-Y. Wang, H. Yin, P. Chou, M. Alam, P. Liang, and B. Chen, “DoRA: Weight-decomposed low-rank adaptation,” arXiv preprint arXiv:2402.09353, 2024.",
    "[10] I. Loshchilov and F. Hutter, “Decoupled weight decay regularization,” in Proc. ICLR, 2019.",
    "[11] S. Khanuja et al., “MuRIL: Multilingual representations for Indian languages,” arXiv preprint arXiv:2103.10730, 2021.",
    "[12] T. Dettmers, A. Pagnoni, A. Holtzman, and L. Zettlemoyer, “QLoRA: Efficient finetuning of quantized LLMs,” in Proc. NeurIPS, vol. 36, 2024.",
]

CSS = f"""
@font-face{{font-family:'NotoDeva';font-weight:700;src:url('fonts/hindi-700.woff2') format('woff2');}}
@font-face{{font-family:'NotoDeva';font-weight:500;src:url('fonts/hindi-500.woff2') format('woff2');}}
@page{{size:420mm 594mm;margin:0}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:420mm;height:594mm;background:#fff}}
body{{font-family:{FONT};color:{INK};font-size:21px;line-height:1.38;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.poster{{width:420mm;height:594mm;display:flex;flex-direction:column;overflow:hidden;background:#fff}}
.hdr{{height:196px;display:flex;align-items:center;justify-content:center;gap:34px;padding:0 30px;border-bottom:3px solid {TEAL}}}
.hdr .hi{{font-family:'NotoDeva','Noto Sans Devanagari',sans-serif;font-weight:700;color:{NAVY};font-size:41px;line-height:1.22;text-align:center;width:470px}}
.hdr img{{height:152px;width:152px;object-fit:contain}}
.hdr .en{{font-weight:700;color:{NAVY};font-size:40px;line-height:1.18;width:470px;font-family:Poppins,Inter,sans-serif}}
.sub{{text-align:center;padding:6px 0 8px;font-weight:600;color:{NAVY};font-size:21px;line-height:1.3;background:#fff}}
.sub .h{{font-family:'NotoDeva',sans-serif;font-weight:700;font-size:22px}}
.ban{{background:{NAVY};color:#fff;display:flex;align-items:center;gap:26px;padding:20px 36px;height:150px}}
.ban .ic{{width:72px;height:72px;border-radius:18px;border:3px solid #5fd0d6;display:flex;align-items:center;justify-content:center;color:#5fd0d6;font-weight:800;font-size:30px}}
.ban .tt{{flex:1}}
.ban h1{{font-family:Poppins,Inter,sans-serif;font-size:42px;line-height:1.14;font-weight:700}}
.ban h1 span{{color:#5fd0d6}}
.ban .ts{{color:#cfe3f3;font-size:21px;margin-top:6px}}
.ban .col{{border-left:2px solid #3b5a85;padding-left:26px;font-size:20px;line-height:1.38}}
.ban .lab{{color:#5fd0d6;font-weight:700;letter-spacing:.14em;font-size:16px;margin-bottom:4px}}
.ban .nm{{font-weight:700;font-size:23px}} .ban .id{{color:#cfe3f3;font-weight:500;margin-left:8px;font-size:21px}}
.ban .mn{{font-weight:700;font-size:26px}} .ban .md{{color:#cfe3f3;font-size:20px}}
.body{{flex:1;display:flex;flex-direction:column;gap:18px;padding:20px 28px 16px;background:#f7f9fc;min-height:0}}
.row{{display:flex;gap:18px;min-height:0}}
.row>.card{{flex:1 1 0;min-width:0}}
.card{{background:#fff;border:2px solid #d9e1ec;border-radius:20px;padding:18px 22px 18px;display:flex;flex-direction:column}}
.card h2{{display:flex;align-items:center;gap:14px;font-family:Poppins,Inter,sans-serif;font-size:29px;color:{NAVY};font-weight:600;margin-bottom:12px;line-height:1.15}}
.card h2 .n{{flex:none;width:42px;height:42px;border-radius:50%;background:{TEAL};color:#fff;font-weight:700;font-size:23px;display:flex;align-items:center;justify-content:center}}
.cardfill{{flex:1}}
.grid2{{display:grid;grid-template-columns:1fr 1fr;gap:12px}}
.mini{{background:{GREY};border:2px solid #dbe4ef;border-radius:14px;padding:11px 14px;font-size:19px;line-height:1.34}}
.mini b.t{{display:block;color:{TEAL};font-size:20px;margin-bottom:2px}}
.call{{background:#fdf1e3;border-left:6px solid {AMBER};border-radius:12px;padding:11px 16px;font-size:20px;line-height:1.36;margin-top:12px}}
.call.g{{background:#e4f4ec;border-left-color:{GREEN}}} .call.b{{background:#e9f0fa;border-left-color:{BLUE}}}
.kgrid{{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}}
.kpi{{background:{TEAL_L};border:2px solid #b8dfe2;border-radius:14px;padding:10px 6px;text-align:center}}
.kv{{font-family:Poppins,Inter,sans-serif;font-weight:700;font-size:38px;line-height:1.1}}
.kl{{font-size:17px;color:{MUTED};font-weight:600;line-height:1.25;margin-top:2px}}
table{{border-collapse:collapse;width:100%;font-size:19px}}
th{{background:{NAVY};color:#fff;text-align:left;padding:7px 10px;font-weight:600}}
td{{padding:6px 10px;border-bottom:1.5px solid #e2e8f0}}
td.hl,th.hl{{background:{TEAL_L}}} th.hl{{background:{TEAL}}}
tr:nth-child(even) td{{background:#f7f9fc}}
tr:nth-child(even) td.hl{{background:#d7eef0}}
.chips{{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px}}
.chip{{background:{GREY};border:2px solid #d3deec;border-radius:999px;padding:4px 14px;font-weight:600;font-size:18px;color:{NAVY}}}
ul.bul{{list-style:none}} ul.bul li{{padding-left:26px;position:relative;margin-bottom:6px;font-size:20px;line-height:1.34}}
ul.bul li:before{{content:'';position:absolute;left:4px;top:9px;width:11px;height:11px;border-radius:50%;background:{TEAL}}}
.svgbox svg{{width:100%;height:auto;display:block}}
.note{{font-size:17px;color:{MUTED};margin-top:8px;line-height:1.3}}
.refs{{font-size:16px;line-height:1.3;color:#2b3a4c}} .refs div{{margin-bottom:5px;padding-left:44px;text-indent:-44px}}
.ack{{font-size:19px;line-height:1.34;margin-bottom:8px}}
.ok{{color:{GREEN};font-weight:700}} .bad{{color:{RED};font-weight:700}}
.ftr{{background:{NAVY};color:#fff;height:58px;display:flex;align-items:center;justify-content:space-between;padding:0 36px;font-size:21px}}
.ftr b{{color:#5fd0d6}}
"""


def card(num, title, body, cls="", style=""):
    return f'<section class="card {cls}" style="{style}"><h2><span class="n">{num}</span>{title}</h2>{body}</section>'


def def export_and_open():
    html_path = os.path.abspath("poster.html")
    pdf_path = os.path.abspath("poster.pdf")
    png_path = os.path.abspath("poster.png")

    browser_candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ]
    browser = next((b for b in browser_candidates if os.path.exists(b)), None)

    if browser:
        try:
            subprocess.run([
                browser, "--headless", "--disable-gpu",
                f"--print-to-pdf={pdf_path}",
                html_path
            ], capture_output=True, timeout=15)
        except Exception:
            pass

        try:
            subprocess.run([
                browser, "--headless", "--disable-gpu",
                "--window-size=1587,2245",
                f"--screenshot={png_path}",
                html_path
            ], capture_output=True, timeout=15)
        except Exception:
            pass

    files = [
        "poster.html", "poster.pdf", "poster.png",
        "architecture.svg", "performance_chart.svg",
        "size_chart.svg", "decision_flow.svg"
    ]
    print("\n" + "=" * 65)
    print(" SpamAdapt Poster Generator - Files Created Successfully:")
    print("=" * 65)
    for fname in files:
        if os.path.exists(fname):
            sz = os.path.getsize(fname)
            sz_str = f"{sz / 1024:.1f} KB" if sz < 1024 * 1024 else f"{sz / (1024 * 1024):.2f} MB"
            print(f"  [+] {fname:<25} ({sz_str:>8})")
    print("=" * 65)
    print(f"Directory: {os.path.abspath('.')}")

    try:
        webbrowser.open(html_path)
        print("Opened poster.html in your default web browser.\n")
    except Exception:
        pass


build_html():
    s1 = card(1, "Abstract &amp; Motivation", f"""
<p>SMS carries OTPs, bank alerts and delivery updates, but also <b>smishing</b> scams: fake UPI messages, KYC threats, electricity-disconnection threats and malicious APK links&nbsp;[1].</p>
<p style="margin-top:8px">A filter trained on older data can label <b>legitimate banking and carrier messages as spam</b>, so users may miss real alerts and lose trust in the filter&nbsp;[3].</p>
<div class="call g"><b>Objective:</b> compare <b>Full Fine-Tuning, LoRA and DoRA</b> on <b>bert-base-uncased</b> for SMS scam detection, using the UCI test split and a separate 220-message external benchmark, while cutting false positives on transactional SMS and keeping the deployed model small.</div>""")
    s2 = card(2, "Problem Statement", f"""
<div class="grid2">
<div class="mini"><b class="t">Legacy dataset limits</b>2011 UCI corpus: over 95% of HAM is casual chat; few structured bank, airline or government notices; dated scam examples.</div>
<div class="mini"><b class="t">Domain shift</b>Models tie transaction IDs, amounts, helpline numbers and links almost only to the spam class.</div>
<div class="mini"><b class="t">Transactional false positives</b>Bank of Baroda UPI alert scored P(SPAM) = 0.9990 (Full FT v2) and 0.9929 (DoRA v2).</div>
<div class="mini"><b class="t">Need for PEFT</b>Full FT updates 109.5M parameters (418.35 MB per checkpoint). LoRA and DoRA train small adapters instead&nbsp;[8], [9].</div>
</div>""")
    s3 = card(3, "Dataset &amp; Experimental Setup", f"""
<div style="display:flex;gap:20px;align-items:stretch">
<div style="flex:1.18;min-width:0">
<div class="kgrid">
{kpi('5,574','Original UCI records')}
{kpi('414','Duplicates removed', RED)}
{kpi('5,160','Final unique records')}
{kpi('4,518','HAM', GREEN)}
{kpi('642','SPAM', RED)}
{kpi('774','UCI test split (fixed)', AMBER)}
</div>
<div class="svgbox" style="margin-top:10px">{SPLIT}</div>
</div>
<div style="flex:1;display:flex;flex-direction:column;gap:12px;min-width:0">
<div class="call b" style="margin-top:0;flex:1"><b style="font-size:26px;color:{BLUE}">+140</b> <b>domain-specific messages</b><br>115 legitimate transactional / banking alerts + 25 phishing. Added to the training set for <b>lora_v3 only</b>; separate from the UCI data.</div>
<div class="call" style="margin-top:0;flex:1"><b style="font-size:26px;color:{AMBER}">220</b> <b>external benchmark messages</b><br>110 HAM + 110 SPAM across 11 categories (10 + 10 each). Used for evaluation only.</div>
</div>
</div>
<div class="note">Training: AdamW, weight decay 0.01, 10% linear warmup, batch size 16, CPU only (Intel Core, PyTorch). Train 3,612 · Validation 774 · Test 774.</div>""")
    s4 = card(4, "Proposed System Architecture", f'<div class="svgbox">{ARCH}</div>')
    s5 = card(5, "Model Configuration &amp; Methodology", f"""
<div class="chips" style="margin-top:0;margin-bottom:10px">
<span class="chip">BERT-base-uncased</span><span class="chip">12 layers</span><span class="chip">Hidden 768</span><span class="chip">12 heads</span><span class="chip">Max length 128</span></div>
<table>
<tr><th>Setting</th><th>Full FT</th><th>LoRA</th><th>DoRA</th></tr>
<tr><td>Trainable params</td><td class="hl">109,483,778</td><td>296,450</td><td>314,882</td></tr>
<tr><td>Share of base</td><td class="hl">all</td><td>0.270%</td><td>0.287%</td></tr>
<tr><td>Rank r / alpha</td><td class="hl">n/a</td><td>8 / 16</td><td>8 / 16</td></tr>
<tr><td>Learning rate</td><td class="hl">2×10⁻⁵</td><td>2×10⁻⁴</td><td>2×10⁻⁴</td></tr>
<tr><td>Threshold τ (v2)</td><td class="hl">0.10</td><td>0.18</td><td>0.18</td></tr>
<tr><td>Checkpoint</td><td class="hl">418.35 MB</td><td>1.82 MB</td><td>1.90 MB</td></tr>
</table>
<div class="note">LoRA / DoRA are injected into the query (Wq) and value (Wv) projections and trained with dropout 0.05. DoRA adds a trainable magnitude vector (18,432 parameters beyond LoRA). lora_v3 uses τ = 0.50 and 2 epochs on the augmented corpus.</div>""")
    s6 = card(6, "Performance Results", f"""
<div class="svgbox">{PERF}</div>
<table style="margin-top:10px">
<tr><th>External false positives (N = 220)</th><th>Full FT v2</th><th>LoRA v2</th><th>DoRA v2</th><th class="hl">LoRA v3</th></tr>
<tr><td>False positives</td><td><b>11</b></td><td class="bad">28</td><td class="bad">26</td><td class="hl ok">11</td></tr>
</table>
<div class="note">UCI test split and external benchmark use different data and protocols; compare bars within a metric, not across the two.</div>""")
    s7 = card(7, "Efficiency &amp; Resource Comparison", f"""
<div class="svgbox">{SIZE}</div>
<div class="kgrid" style="margin-top:10px">
{kpi('99.55%','smaller checkpoint (LoRA/DoRA vs Full FT)', GREEN)}
{kpi('29.3%','less CPU training time (LoRA: 29m 40s vs 41m 59s)', TEAL)}
{kpi('1.14–1.21 MB','adapter weights to transmit', BLUE)}
</div>""")
    s8 = card(8, "Transactional False-Positive Analysis &amp; Decision Safety", f"""
<p style="font-size:20px">Legacy-trained v2 models scored genuine bank and telecom alerts above 0.98. Training <b>lora_v3</b> with 140 domain examples (no keyword or regex rules) cut external false positives <b>28 → 11</b>.</p>
<div class="svgbox" style="margin-top:12px">{FLOW}</div>
<table style="margin-top:8px;font-size:18px">
<tr><th>P(SPAM) on test fixture</th><th>Full FT v2</th><th>LoRA v2</th><th>DoRA v2</th><th class="hl">LoRA v3</th></tr>
<tr><td>A: Bank of Baroda UPI</td><td class="bad">0.9990</td><td class="bad">0.9931</td><td class="bad">0.9929</td><td class="hl ok">0.0076</td></tr>
<tr><td>B: Jio reverification</td><td class="bad">0.9989</td><td class="bad">0.9892</td><td class="bad">0.9886</td><td class="hl ok">0.1657</td></tr>
</table>
<div class="note">Band [0.25, 0.75) routed 20 benchmark messages (9.1%) to review; decided accuracy 86.00% at 90.9% coverage. Only two fixtures tested; broader validation needed.</div>""")
    s9 = card(9, "Conclusion &amp; Future Work", f"""
<ul class="bul">
<li><b>Full Fine-Tuning v2</b> had the highest external accuracy: <b>87.73%</b>.</li>
<li>Domain-specific training lifted <b>LoRA v3</b> external accuracy from <b>76.82% to 83.18%</b>.</li>
<li>External false positives fell from <b>28 to 11</b>.</li>
<li>LoRA and DoRA need far less checkpoint storage (1.82 / 1.90 MB vs 418.35 MB).</li>
</ul>
<div class="note" style="margin-top:0;margin-bottom:8px">The external benchmark is small and 1:1 balanced, so results are preliminary.</div>
<b style="color:{TEAL};font-size:21px">Future work</b>
<div class="chips"><span class="chip">Larger real-world SMS data</span><span class="chip">Multilingual / Hinglish SMS</span><span class="chip">QLoRA &amp; quantization</span><span class="chip">Active learning</span><span class="chip">Better probability calibration</span></div>""")
    s10 = card(10, "Acknowledgment &amp; References", f"""
<div class="ack">We thank the Department of Computer Science and Engineering, Indian Institute of Information Technology Vadodara, for computing resources and academic support.</div>
<div class="refs">{''.join(f'<div>{esc(r)}</div>' for r in REFS)}</div>
<div class="note" style="margin-top:2px">Selected references; numbering follows the SpamAdapt paper.</div>""")

    body = f"""
<div class="row">{s1}{s2}</div>
<div class="row">{s3}</div>
<div class="row">{s4}</div>
<div class="row">{s5}{s6}</div>
<div class="row">{s7}{s8}</div>
<div class="row">{s9}{s10}</div>"""

    doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>SpamAdapt – A2 Poster</title>
<style>{CSS}</style></head><body><div class="poster">
<div class="hdr">
 <div class="hi">भारतीय<br>सूचना प्रौद्योगिकी<br>संस्थान वडोदरा</div>
 <img src="iiitv_logo.png" alt="IIIT Vadodara logo">
 <div class="en">Indian<br>Institute of Information<br>Technology Vadodara</div>
</div>
<div class="sub"><span class="h">(शिक्षा मंत्रालय, भारत सरकार के अधीन राष्ट्रीय महत्व का संस्थान)</span><br>(An Institution of National Importance under Ministry of Education, Govt. of India)</div>
<div class="ban">
 <div class="ic">SA</div>
 <div class="tt"><h1><span>SpamAdapt:</span> Comparing Full Fine-Tuning, LoRA, and DoRA for SMS Scam Detection</h1></div>
 <div class="col"><div class="lab">TEAM</div>
  <div><span class="nm">Akash Uchachariya</span><span class="id">202451011</span></div>
  <div><span class="nm">Mori Umang</span><span class="id">202451110</span></div>
  <div><span class="nm">Keval Bamarotiya</span><span class="id">202451088</span></div></div>
 <div class="col"><div class="lab">MENTOR</div>
  <div class="mn">Dr. Rishabh Gupta</div>
  <div class="md">Dept. of CSE, IIIT Vadodara<br>B.Tech Design Project, 2026<br>Exhibition, 5–6 Nov 2026</div></div>
</div>
<div class="body">{body}</div>
<div class="ftr"><span><b>Mentor:</b> Dr. Rishabh Gupta</span><span>IIIT Vadodara · Gandhinagar, Gujarat, India</span></div>
</div></body></html>"""
    open("poster.html", "w", encoding="utf-8").write(doc)


def export_and_open():
    html_path = os.path.abspath("poster.html")
    pdf_path = os.path.abspath("poster.pdf")
    png_path = os.path.abspath("poster.png")

    browser_candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ]
    browser = next((b for b in browser_candidates if os.path.exists(b)), None)

    if browser:
        temp_dir = os.path.join(tempfile.gettempdir(), "poster_browser_session")
        try:
            subprocess.run([
                browser, "--headless=new", "--disable-gpu",
                f"--user-data-dir={temp_dir}",
                f"--print-to-pdf={pdf_path}",
                html_path
            ], capture_output=True, timeout=10)
        except Exception:
            pass

        try:
            subprocess.run([
                browser, "--headless=new", "--disable-gpu",
                f"--user-data-dir={temp_dir}",
                "--window-size=1587,2245",
                f"--screenshot={png_path}",
                html_path
            ], capture_output=True, timeout=10)
        except Exception:
            pass

    files = [
        "poster.html", "poster.pdf", "poster.png",
        "architecture.svg", "performance_chart.svg",
        "size_chart.svg", "decision_flow.svg"
    ]
    print("\n" + "=" * 65)
    print(" SpamAdapt Poster Generator - Files Created Successfully:")
    print("=" * 65)
    for fname in files:
        if os.path.exists(fname):
            sz = os.path.getsize(fname)
            sz_str = f"{sz / 1024:.1f} KB" if sz < 1024 * 1024 else f"{sz / (1024 * 1024):.2f} MB"
            print(f"  [+] {fname:<25} ({sz_str:>8})")
    print("=" * 65)
    print(f"Directory: {os.path.abspath('.')}")

    try:
        webbrowser.open(html_path)
        print("Opened poster.html in your default web browser.\n")
    except Exception:
        pass


def export_and_open():
    html_path = os.path.abspath("poster.html")
    pdf_path = os.path.abspath("poster.pdf")
    png_path = os.path.abspath("poster.png")

    browser_candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ]
    browser = next((b for b in browser_candidates if os.path.exists(b)), None)

    if browser:
        try:
            subprocess.run([
                browser, "--headless", "--disable-gpu",
                f"--print-to-pdf={pdf_path}",
                html_path
            ], capture_output=True, timeout=15)
        except Exception:
            pass

        try:
            subprocess.run([
                browser, "--headless", "--disable-gpu",
                "--window-size=1587,2245",
                f"--screenshot={png_path}",
                html_path
            ], capture_output=True, timeout=15)
        except Exception:
            pass

    files = [
        "poster.html", "poster.pdf", "poster.png",
        "architecture.svg", "performance_chart.svg",
        "size_chart.svg", "decision_flow.svg"
    ]
    print("\n" + "=" * 65)
    print(" SpamAdapt Poster Generator - Files Created Successfully:")
    print("=" * 65)
    for fname in files:
        if os.path.exists(fname):
            sz = os.path.getsize(fname)
            sz_str = f"{sz / 1024:.1f} KB" if sz < 1024 * 1024 else f"{sz / (1024 * 1024):.2f} MB"
            print(f"  [+] {fname:<25} ({sz_str:>8})")
    print("=" * 65)
    print(f"Directory: {os.path.abspath('.')}")

    try:
        webbrowser.open(html_path)
        print("Opened poster.html in your default web browser.\n")
    except Exception:
        pass


build_html()
export_and_open()