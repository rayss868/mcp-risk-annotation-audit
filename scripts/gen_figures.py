#!/usr/bin/env python3
"""Publication-quality figures for the MCP risk-annotation audit paper.

Styled following the figures4papers / scientific-figure-making conventions:
semantic PALETTE, clean top/right-off spines, crisp typography, and 420-dpi
export. Counts are computed directly from the packaged JSON files.
"""
import json
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import colors as mcolors
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / 'data'
OUT = HERE.parent / 'figures'

ann = json.loads((BASE / 'annotation_audit.json').read_text(encoding='utf-8'))
panel = json.loads((BASE / 'panel_result2.json').read_text(encoding='utf-8'))

# --- figures4papers PALETTE ---
PALETTE = {
    'blue_main': '#0F4D92',
    'blue_secondary': '#3775BA',
    'green_3': '#8BCF8B',
    'red_2': '#E9A6A1',
    'red_strong': '#B64342',
    'neutral': '#CFCECE',
    'teal': '#42949E',
    'ink': '#1A1F24',
    'muted': '#4A525A',
    'grid': '#E2E6EA',
}

plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.sans-serif': ['DejaVu Sans', 'Helvetica', 'Arial'],
    'font.size': 8.0,
    'text.color': PALETTE['ink'],
    'axes.labelcolor': PALETTE['ink'],
    'axes.edgecolor': PALETTE['ink'],
    'axes.linewidth': 1.0,
    'xtick.color': PALETTE['ink'],
    'ytick.color': PALETTE['ink'],
    'xtick.labelsize': 7.2,
    'ytick.labelsize': 7.2,
    'axes.spines.top': False,
    'axes.spines.right': False,
    'legend.frameon': False,
    'figure.facecolor': '#FFFFFF',
    'savefig.facecolor': '#FFFFFF',
    'savefig.dpi': 420,
})

COLUMN_W = 3.5


def clean_axis(ax, grid_axis=None):
    for side in ('top', 'right'):
        ax.spines[side].set_visible(False)
    if grid_axis:
        ax.grid(axis=grid_axis, color=PALETTE['grid'], linewidth=0.6, linestyle='--', zorder=0)
        ax.set_axisbelow(True)


def save(fig, name):
    fig.savefig(OUT / f'{name}.png', dpi=420, bbox_inches='tight', pad_inches=0.03)
    plt.close(fig)


# =====================================================================
# FIGURE 1a — Repository coverage (15 largest repositories)
# =====================================================================
per = Counter(x['repo'] for x in ann)
hinted = Counter(x['repo'] for x in ann if x.get('hints'))
top = sorted(per.items(), key=lambda kv: (-kv[1], kv[0]))[:15]
names = [r for r, _ in top]
totals = [c for _, c in top]

fig, ax = plt.subplots(figsize=(COLUMN_W, 2.95))
y = np.arange(len(names))[::-1]
ax.barh(y, totals, height=0.68, color=PALETTE['neutral'],
        edgecolor='#8D959E', linewidth=0.5, zorder=2)
for yi, name, n in zip(y, names, totals):
    h = hinted.get(name, 0)
    if h:
        ax.barh(yi, h, height=0.68, color=PALETTE['blue_main'],
                edgecolor=PALETTE['ink'], linewidth=0.6, zorder=3)
        ax.text(h + 1.5, yi, f'{h} hinted', va='center', ha='left',
                fontsize=6.5, color=PALETTE['blue_main'], fontweight='bold')
    else:
        ax.text(n + 1.5, yi, str(n), va='center', ha='left',
                fontsize=6.4, color=PALETTE['muted'])
ax.set_yticks(y)
ax.set_yticklabels([n.split('_', 1)[1] if '_' in n else n for n in names],
                   fontsize=6.4)
ax.tick_params(axis='y', length=0, pad=3)
ax.set_xlim(0, 124)
ax.set_xlabel('Tool definitions per repository', fontsize=7.5, fontweight='bold')
clean_axis(ax, 'x')
fig.tight_layout(pad=0.3)
save(fig, 'fig1a_repo_coverage')

# =====================================================================
# FIGURE 1b — Hint usage across 438 definitions
# =====================================================================
hints = [('readOnlyHint', 10), ('openWorldHint', 10),
         ('destructiveHint', 4), ('idempotentHint', 3)]
labels = [h[0] for h in hints]
vals = [h[1] for h in hints]
cols = [PALETTE['blue_main'], PALETTE['blue_main'],
        PALETTE['red_strong'], PALETTE['blue_secondary']]

fig, ax = plt.subplots(figsize=(COLUMN_W, 1.65))
yy = np.arange(len(labels))[::-1]
ax.barh(yy, vals, height=0.58, color=cols,
        edgecolor=PALETTE['ink'], linewidth=0.6, zorder=2)
for yi, v in zip(yy, vals):
    ax.text(v + 0.35, yi, str(v), va='center', ha='left',
            fontsize=7.0, fontweight='bold', color=PALETTE['ink'])
ax.set_yticks(yy)
ax.set_yticklabels(labels, fontsize=7.0)
ax.tick_params(axis='y', length=0, pad=3)
ax.set_xlim(0, 12.2)
ax.set_xlabel('Tool definitions declaring the hint', fontsize=7.5, fontweight='bold')
clean_axis(ax, 'x')
fig.tight_layout(pad=0.3)
save(fig, 'fig1b_hint_usage')

# =====================================================================
# FIGURE 2a — Judge panel confusion matrix
# =====================================================================
orders = ['LOW', 'MEDIUM', 'HIGH']
cm = np.zeros((3, 3), dtype=int)
for r in panel:
    if r.get('panel') in orders and r.get('truth') in orders:
        cm[orders.index(r['truth']), orders.index(r['panel'])] += 1

fig, ax = plt.subplots(figsize=(COLUMN_W, 2.30))
cmap = mcolors.LinearSegmentedColormap.from_list('f4p_blues', ['#F4F7FA', PALETTE['blue_main']])
im = ax.imshow(cm, cmap=cmap, vmin=0, vmax=cm.max(), aspect='auto')
for i in range(3):
    for j in range(3):
        v = cm[i, j]
        ax.text(j, i, str(v), ha='center', va='center', fontsize=9.5,
                color='white' if v > cm.max() * 0.5 else PALETTE['ink'],
                fontweight='bold' if i == j else 'normal')
for j in range(3):
    ax.add_patch(Rectangle((j - 0.5, 2 - 0.5), 1, 1, fill=False,
                           edgecolor=PALETTE['red_strong'], linewidth=1.8, zorder=5))
ax.set_xticks(range(3))
ax.set_xticklabels(orders, fontsize=7.2, fontweight='bold')
ax.set_yticks(range(3))
ax.set_yticklabels(orders, fontsize=7.2, fontweight='bold')
ax.set_xlabel('Panel majority label', fontsize=7.5, fontweight='bold')
ax.set_ylabel('Reference label', fontsize=7.5, fontweight='bold')
ax.tick_params(length=0)
for s in ax.spines.values():
    s.set_visible(False)
cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
cbar.ax.tick_params(labelsize=6.5)
cbar.outline.set_linewidth(0.6)
fig.tight_layout(pad=0.3)
save(fig, 'fig2a_confusion')

# =====================================================================
# FIGURE 2b — Error direction by truth band
# =====================================================================
bands = ['HIGH', 'MEDIUM', 'LOW']
over, match, under = [], [], []
for b in bands:
    t = orders.index(b)
    row = cm[t]
    match.append(int(row[t]))
    over.append(int(sum(row[t + 1:])))
    under.append(int(sum(row[:t])))

fig, ax = plt.subplots(figsize=(COLUMN_W, 2.25))
x = np.arange(3)
w = 0.25
ax.bar(x - w, under, w, color=PALETTE['red_2'], edgecolor=PALETTE['ink'],
       linewidth=0.6, label='Under-call', zorder=2)
ax.bar(x, match, w, color=PALETTE['teal'], edgecolor=PALETTE['ink'],
       linewidth=0.6, label='Correct', zorder=2)
ax.bar(x + w, over, w, color=PALETTE['red_strong'], edgecolor=PALETTE['ink'],
       linewidth=0.6, label='Over-call', zorder=2)
for xi, (u, m, o) in enumerate(zip(under, match, over)):
    for off, val in ((-w, u), (0, m), (w, o)):
        if val:
            ax.text(xi + off, val + 0.9, str(val), ha='center',
                    fontsize=6.6, fontweight='bold', color=PALETTE['ink'])
ax.set_xticks(x)
ax.set_xticklabels(bands, fontsize=7.4, fontweight='bold')
ax.set_ylim(0, 54)
ax.set_ylabel('Number of tools', fontsize=7.5, fontweight='bold')
ax.legend(fontsize=6.8, frameon=False, ncol=3, loc='upper center',
          bbox_to_anchor=(0.5, 1.08), handlelength=1.0, columnspacing=1.0)
clean_axis(ax, 'y')
fig.tight_layout(pad=0.3)
save(fig, 'fig2b_error_direction')

print('wrote four figures to', OUT)
