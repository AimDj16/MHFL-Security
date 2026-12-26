"""The main figures of the paper, in one style and at one column width (3.5 in). All numbers come from image_messages.py.

  python paper_figures.py OUTPUT_FOLDER [img-results.zip ids-clients.zip ids-deep.zip]

  1  model heterogeneity alone (message 2) and data heterogeneity alone (message 1)
  2  model heterogeneity added to non-IID data (message 3)
  3  the damage is unequal between the sizes and can last (message 4)
  4  server training (message 5), with the collapsed runs
  5  kept free for the targeted attacks

One colour per method in every figure. Filled mark = claim (clear in points and in percent of the clean score; FedRolex on the images also in rounds 33-96).
"""
import statistics as st
import sys
from pathlib import Path

import ids_rounds as r
import image_base as b
import image_messages as w
import image_sharing as g

WIDTH = 3.5
COLOR = {'FedAvg': '#B8650A', 'ClusterFedAvg': '#B5322D', 'HeteroFL': '#0072B2', 'FedRolex': '#4A4A4A', 'FedDF': '#00795C', 'DCFL-S4': '#8A3B7A'}
SHAPE = {'FedAvg': '^', 'ClusterFedAvg': 'D', 'HeteroFL': 'o', 'FedRolex': 's', 'FedDF': 'o', 'DCFL-S4': 's'}
GREY, FAINT = '#6B6B6B', '#E3E3E3'
SHORT = {'5g-nidd': '5G-NIDD', 'ton-iot': 'ToN-IoT', 'cifar10': 'CIFAR-10', 'fashion-mnist': 'Fashion-\nMNIST'}
SEP, STEP = w.H1S['ClusterFedAvg'], 8
HS, HSM = ('HS', 'FedAvg'), ('HSM', 'ClusterFedAvg')


# ---------------------------------------------------------------- numbers

def forest(x, y=None, z=None):
    """(mean, low, high, claim)"""
    return (*r.interval(x), g.claim(x, y, z) == 'yes')


def first(all_):
    """{attack: {dataset: {method: forest}}}; FedAvg is HS minus HOM, the others HM minus HOM."""
    return {q: {d: {**{m: forest(*all_.values(d, q, w.H1[m])) for m in r.MIXED}, 'FedAvg': (*forest(*all_.values(d, q, w.HS)), all_.values(d, q, w.HS)[0])} for d in w.ORDER}
            for q in ('sign_flip-30', 'label_random-30', 'gaussian-30')}


def second(all_):
    """{share: {dataset: (clean HS, attacked HS, seeds HS, clean HSM, attacked HSM, seeds HSM, points, percent)}}"""
    out = {}
    for q in w.SIGN[:2]:
        for d in w.ORDER:
            runs, inside = all_.at(d)
            with inside:
                row = []
                for arm in (HS, HSM):
                    level = lambda cell: [None if None in (v := [runs.level(d, s, *arm, cell, z, by_evasion=False) for z in r.SIZES]) else st.fmean(v) for s in r.SEEDS]
                    clean, hit = level('clean'), level(q)
                    row += [st.fmean(c for c, h in zip(clean, hit) if h is not None), st.fmean(h for h in hit if h is not None), [h for h in hit if h is not None]]
            x, y, _ = all_.values(d, q, SEP)
            out.setdefault(q, {})[d] = (*row, *((v, 'complete') if None not in v else (v, 'collapsed') for v in (x, y)))
    return out


def gaps(all_, cell='sign_flip-10'):
    return {d: {arm: all_.values(d, cell, {arm: 1}, what='gap')[0] for arm in (HS, HSM)} for d in w.ORDER}


def course(all_, d, arm, cell='sign_flip-20'):
    """[(last round of the block, mean, low, high)] of the damage in blocks of eight rounds."""
    runs, inside = all_.at(d)
    with inside:
        last = 192 if d in b.DATASETS else 256
        return [(e, *r.interval([runs.damage(d, s, *arm, cell, range(e - STEP + 1, e + 1)) for s in r.SEEDS])) for e in range(STEP, last + 1, STEP)]


def fourth(all_):
    """(rows for the forest, {dataset: {method: collapsed runs of five}})"""
    rows = []
    for d in w.ORDER:
        rows.append((SHORT[d].replace('\n', ''), {m: forest(*all_.values(d, 'label_random-30', w.H2[m])) for m in w.SERVER}))
        if d == '5g-nidd':
            rows.append(('without the pair', {m: forest(*all_.without('label_random-30', w.H2[m])) for m in w.SERVER}))
    return rows, {d: {m: all_.collapsed(d, ('HSM', m), 'sign_flip-30') for m in ('ClusterFedAvg', *w.SERVER)} for d in w.ORDER}


# ---------------------------------------------------------------- drawing

def style(plt):
    plt.rcParams.update({
        'font.family': 'sans-serif', 'font.sans-serif': ['Arial', 'Helvetica', 'Liberation Sans', 'DejaVu Sans'], 'font.size': 8, 'axes.labelsize': 8, 'axes.titlesize': 8, 'axes.titlelocation': 'left',
        'legend.fontsize': 7, 'xtick.labelsize': 7, 'ytick.labelsize': 7, 'legend.frameon': False, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.linewidth': .7,
        'xtick.major.width': .7, 'ytick.major.width': .7, 'savefig.dpi': 600, 'savefig.bbox': 'standard', 'pdf.fonttype': 42})


def mark(ax, m, x, y, claim, size=4.2):
    ax.plot(x, y, SHAPE[m], color=COLOR[m], mfc=COLOR[m] if claim else 'white', ms=size - (.6 if SHAPE[m] == 'D' else 0), mew=.9, zorder=3)


def key(plt, m, **how):
    return plt.Line2D([], [], ls='', marker=SHAPE[m], color=COLOR[m], ms=4.2, **how)


def figure1(plt, data):
    fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 5.0), sharey=True, sharex=True)
    fig.subplots_adjust(left=.2, right=.985, top=.905, bottom=.205, wspace=.07)
    names = {'sign_flip-30': 'Sign flip', 'label_random-30': 'Random flip', 'gaussian-30': 'Gaussian'}
    y, ticks = 0, []
    for q, rows in data.items():
        y += 1.05
        axes[0].text(-.52, y - .72, names[q], transform=axes[0].get_yaxis_transform(), fontsize=8, fontweight='bold', va='center', bbox=dict(fc='white', ec='none', pad=.6), zorder=4)
        for d in w.ORDER:
            for m, at in zip(r.MIXED, (-.25, 0, .25)):
                mean, low, high, claim = rows[d][m]
                axes[0].plot([low, high], [y + at] * 2, color=COLOR[m], lw=1)
                mark(axes[0], m, mean, y + at, claim, 3.6)
            mean, low, high, claim, seeds = rows[d]['FedAvg']
            axes[1].plot([low, high], [y] * 2, color=COLOR['FedAvg'], lw=1.2)
            axes[1].plot(seeds, [y + .3] * 5, 'o', color=COLOR['FedAvg'], ms=1.5, mew=0, alpha=.7)
            mark(axes[1], 'FedAvg', mean, y, claim, 4.6)
            ticks.append((y, SHORT[d]))
            y += 1
    for ax, title in zip(axes, ('a  Mixed model sizes\n    alone (IID data)', 'b  Non-IID data alone\n    (one common size)')):
        ax.axvline(0, color=GREY, lw=.7, zorder=0)
        ax.grid(axis='x', color=FAINT, lw=.5)
        ax.set_axisbelow(True)
        ax.set_title(title, pad=4)
        ax.set_xlim(-13, 79)
        ax.set_xticks((0, 25, 50, 75))
        ax.tick_params(axis='y', length=0)
        ax.spines['left'].set_visible(False)
    axes[0].set_yticks([v for v, _ in ticks], [v for _, v in ticks], linespacing=1)
    axes[0].set_ylim(y - .45, -.05)
    fig.text(.59, .135, 'Extra damage (points of macro-F1)', ha='center', fontsize=8)
    fig.legend([key(plt, m) for m in (*r.MIXED, 'FedAvg')] + [plt.Line2D([], [], ls='', marker='o', color=GREY, mfc=v, ms=4.2) for v in (GREY, 'white')],
               [*r.MIXED, 'FedAvg', 'clear on both scales', 'no claim'], loc='lower center', ncols=3, bbox_to_anchor=(.5, .0), columnspacing=1.2, handletextpad=.3)
    return fig


def figure2(plt, data):
    fig, axes = plt.subplots(2, 1, figsize=(WIDTH, 5.3), sharex=True)
    fig.subplots_adjust(left=.2, right=.68, top=.905, bottom=.155, hspace=.42)
    for ax, (q, rows), title in zip(axes, data.items(), ('a  30 % attackers (registered)', 'b  20 % attackers (exploratory emphasis)')):
        ax.set_title(title, x=-.41, pad=21)
        for i, d in enumerate(w.ORDER):
            row = rows[d]
            for j, m in enumerate(('FedAvg', 'ClusterFedAvg')):
                clean, hit, seeds = row[3 * j:3 * j + 3]
                y = i * 1.25 + .5 * j
                ax.plot([hit, clean], [y, y], color=COLOR[m], lw=2, alpha=.35, solid_capstyle='butt')
                ax.plot(clean, y, SHAPE[m], color=COLOR[m], mfc='white', ms=4.2, mew=.9)
                ax.plot(hit, y, SHAPE[m], color=COLOR[m], ms=4.2, mew=.9)
                ax.plot(seeds, [y + .2] * len(seeds), 'o', color=COLOR[m], ms=1.4, mew=0, alpha=.7)
                if len(seeds) < 5:
                    ax.text(clean + 4, y, f'n = {len(seeds)}', fontsize=7, va='center')
            where = dict(transform=ax.get_yaxis_transform(), va='center', fontsize=7, ha='center')
            if row[6][1] == 'collapsed':
                gone = row[6][0].count(None)
                ax.text(1.32, i * 1.25 + .25, f"{gone} run{'s' * (gone > 1)} collapsed", **where)
            else:
                for at, (x, _) in zip((1.17, 1.47), row[6:]):
                    ax.text(at, i * 1.25 + .25, f'{st.fmean(x):+.1f}'.replace('-', '\N{MINUS SIGN}'), fontweight='bold' if r.verdict(x) in ('MORE', 'LESS') else 'normal', **where)
        for at, name in ((1.17, 'points'), (1.47, '% of clean')):
            ax.text(at, -.5, name, transform=ax.get_yaxis_transform(), ha='center', va='center', fontsize=7)
        ax.text(1.32, -.95, 'Extra damage', transform=ax.get_yaxis_transform(), ha='center', va='center', fontsize=7)
        ax.axvline(15, color=GREY, lw=.7, ls=(0, (3, 2)), zorder=0)
        ax.set_yticks([i * 1.25 + .25 for i in range(4)], [SHORT[d] for d in w.ORDER], linespacing=1)
        ax.tick_params(axis='y', length=0)
        ax.spines['left'].set_visible(False)
        ax.set_ylim(4.75, -.35)
        ax.set_xlim(-3, 101)
        ax.set_xticks((0, 25, 50, 75, 100))
        ax.tick_params(axis='x', labelbottom=True)
    axes[1].set_xlabel('Macro-F1 (%)')
    fig.legend([key(plt, 'FedAvg'), key(plt, 'ClusterFedAvg')] + [plt.Line2D([], [], ls='', marker='o', color=GREY, mfc=v, ms=4.2) for v in ('white', GREY)],
               ['FedAvg, one common size', 'ClusterFedAvg, mixed sizes', 'no attack', 'under attack'], loc='lower center', ncols=2, bbox_to_anchor=(.5, 0), columnspacing=1.2, handletextpad=.3)
    return fig


def figure3(plt, gap, lines):
    fig = plt.figure(figsize=(WIDTH, 5.3))
    top = fig.add_axes((.14, .735, .845, .205))
    for i, d in enumerate(w.ORDER):
        for arm, at in ((HS, -.17), (HSM, .17)):
            m, x = arm[1], gap[d][arm]
            top.plot([i + at + .11 + .0 * v for v in x], x, 'o', color=COLOR[m], ms=1.7, mew=0, alpha=.7)
            top.plot(i + at, st.fmean(x), SHAPE[m], color=COLOR[m], ms=5 if m == 'FedAvg' else 4.4)
    top.set_xticks(range(4), ['5G-NIDD', 'ToN-IoT', 'CIFAR-10', 'Fashion-MNIST'])
    top.set_xlim(-.5, 3.5)
    top.set_ylim(0, max(v for q in gap.values() for x in q.values() for v in x) * 1.08)
    top.set_ylabel('Gap (points)')
    top.set_title('a  Unequal: worst minus best size, 10 % attackers', x=-.155, pad=5)
    high = max(v[3] for q in lines.values() for v in q)
    low = min(v[2] for q in lines.values() for v in q)
    axes = []
    for i, d in enumerate(w.ORDER):
        ax = fig.add_axes((.14 + .435 * (i % 2), .405 - .265 * (i // 2), .41, .205))
        axes.append(ax)
        last = lines[d, HS][-1][0]
        ax.axvspan(0, 96, color='#EFEFEF', lw=0, zorder=0)
        ax.axhline(0, color=GREY, lw=.6, zorder=1)
        for arm in (HS, HSM):
            m, q = arm[1], lines[d, arm]
            x = [v[0] - STEP / 2 for v in q]
            ax.fill_between(x, [v[2] for v in q], [v[3] for v in q], color=COLOR[m], alpha=.18, lw=0)
            ax.plot(x, [v[1] for v in q], color=COLOR[m], lw=1.3, marker=SHAPE[m], markevery=(2 if m == 'FedAvg' else 4, 5), ms=3.2)
        ax.set_ylim(low - 3, 90)
        ax.set_xlim(0, last)
        ax.set_xticks((0, 96, last) if last == 192 else (0, 96, 176, last))
        for v, side in zip((0, -1), ('left', 'right')):
            ax.get_xticklabels()[v].set_ha(side)
        ax.text(.98, .99, SHORT[d].replace('\n', ''), transform=ax.transAxes, ha='right', va='top', fontsize=8)
        ax.set_yticks((0, 25, 50, 75))
        if i % 2:
            ax.set_yticklabels([])
        else:
            ax.set_ylabel('Damage (points)')
        if i > 1:
            ax.set_xlabel('Round')
    axes[0].set_title('b  Can last: damage over the rounds, 20 % attackers', x=-.32, pad=5)
    axes[0].text(48, 86, 'attack', ha='center', va='top', fontsize=7, color=GREY)
    fig.legend([plt.Line2D([], [], color=COLOR[m], marker=SHAPE[m], ms=4, lw=1.3) for m in ('FedAvg', 'ClusterFedAvg')], ['FedAvg, one common size', 'ClusterFedAvg, mixed sizes'],
               loc='lower center', ncols=2, bbox_to_anchor=(.5, 0), columnspacing=1.2, handletextpad=.5)
    return fig


def figure4(plt, rows, stops):
    fig = plt.figure(figsize=(WIDTH, 4.1))
    ax = fig.add_axes((.27, .555, .715, .365))
    for i, (name, data) in enumerate(rows):
        for m, at in zip(w.SERVER, (-.17, .17)):
            mean, low, high, claim = data[m]
            ax.plot([low, high], [i + at] * 2, color=COLOR[m], lw=1.2)
            mark(ax, m, mean, i + at, claim, 4.4)
    ax.axvline(0, color=GREY, lw=.7, zorder=0)
    ax.grid(axis='x', color=FAINT, lw=.5)
    ax.set_axisbelow(True)
    ax.set_yticks(range(len(rows)), [n for n, _ in rows])
    ax.set_ylim(len(rows) - .05, -.95)
    ax.set_xlim(-17, 17)
    ax.set_xticks((-15, -10, -5, 0, 5, 10, 15))
    ax.tick_params(axis='y', length=0)
    ax.spines['left'].set_visible(False)
    ax.set_xlabel('Damage minus that of ClusterFedAvg (points)', x=.42)
    ax.text(-16.5, -.68, 'server training helps', fontsize=7, color=GREY, va='center', bbox=dict(fc='white', ec='none', pad=.5))
    ax.text(16.5, -.68, 'server training hurts', fontsize=7, color=GREY, ha='right', va='center', bbox=dict(fc='white', ec='none', pad=.5))
    ax.set_title('a  IID data, mixed sizes, random flip 30 %', x=-.375, pad=5)
    low = fig.add_axes((.27, .12, .715, .235))
    for i, d in enumerate(w.ORDER):
        for j, m in enumerate(('ClusterFedAvg', *w.SERVER)):
            for n in range(5):
                low.plot(j * 6.6 + n, i, 's', color=COLOR[m], mfc=COLOR[m] if n < stops[d][m] else 'white', ms=5, mew=.8)
    for j, m in enumerate(('ClusterFedAvg', *w.SERVER)):
        low.text(j * 6.6 + 2, -.95, w.label(m), ha='center', va='center', fontsize=7)
    low.set_yticks(range(4), [SHORT[d].replace('\n', '') for d in w.ORDER])
    low.set_xticks([])
    low.set_ylim(3.6, -1.3)
    low.set_xlim(-.8, 18)
    low.tick_params(axis='y', length=0)
    for side in low.spines.values():
        side.set_visible(False)
    low.set_title('b  Non-IID data, mixed sizes, sign flip 30 %:\n    collapsed runs of five (filled)', x=-.375, pad=3)
    fig.legend([key(plt, m) for m in w.SERVER], ['FedDF', 'DC-FL (our method)'], loc='lower center', ncols=2, bbox_to_anchor=(.6, 0), columnspacing=1.5, handletextpad=.3)
    return fig


def draw(all_, plt):
    """{file name: figure}"""
    style(plt)
    lines = {(d, arm): course(all_, d, arm) for d in w.ORDER for arm in (HS, HSM)}
    return {'fig1_heterogeneity_alone.png': figure1(plt, first(all_)), 'fig2_sizes_with_noniid.png': figure2(plt, second(all_)),
            'fig3_unequal_and_lasting.png': figure3(plt, gaps(all_), lines), 'fig4_server_training.png': figure4(plt, *fourth(all_))}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    ids = Path.home() / 'MHFL-IDS-ANALYSIS'
    paths = [Path(v) for v in argv[1:]] or [Path.home() / 'MHFL-IMAGE-ANALYSIS/img-results.zip', ids / 'ids-clients.zip', ids / 'ids-deep.zip']
    for name, fig in draw(w.Four(*paths), plt).items():
        fig.savefig(Path(argv[0]) / name)
        plt.close(fig)
        print(name)
    return 0


if __name__ == '__main__':
    sys.exit(main())
