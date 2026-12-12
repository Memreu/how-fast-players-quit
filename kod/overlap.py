import itertools
def check(fig, pad=0.3):
    fig.canvas.draw(); r = fig.canvas.get_renderer(); k = 25.4 / fig.dpi
    items = []
    for t in fig.findobj(matplotlib_text):
        s = t.get_text()
        if not s.strip() or not t.get_visible(): continue
        bb = t.get_window_extent(r)
        if bb.width < 1: continue
        items.append((s.replace('\n', '/')[:40], bb))
    out = []
    for (a, ba), (b, bb) in itertools.combinations(items, 2):
        ix = min(ba.x1, bb.x1) - max(ba.x0, bb.x0); iy = min(ba.y1, bb.y1) - max(ba.y0, bb.y0)
        if ix * k > pad and iy * k > pad: out.append((a, b, round(ix * k, 1), round(iy * k, 1)))
    return out
import matplotlib.text
def matplotlib_text(a): return isinstance(a, matplotlib.text.Text)
