"""标题相似去重工具（news-radar Step 3 辅助）

用法：
    python dedup.py items.yaml            # 输出去重后的 YAML
    python dedup.py items.yaml --report   # 输出去重报告（哪些被合并了）

输入 YAML 格式：条目数组，每项至少含 title，可选 url / date / signal_class /
confidence / sentiment。

去重逻辑与 references/03-dedup.md 一致：URL 去重 → 标题相似去重 → 事件去重。
judicial 类不做事件去重（同期多起独立诉讼各有意义）。
"""
import sys
import re
import datetime
from difflib import SequenceMatcher

try:
    import yaml
except ImportError:
    sys.exit('需要 pyyaml。请用 VC-Desk 的 venv：\n'
             '  /Users/zhangrenzheng/.workbuddy/binaries/python/envs/default/bin/python')

# 媒体名前后缀
MEDIA_PAT = re.compile(
    r'(36氪首发|36氪|投中网|投中|IT桔子|界面新闻|创业邦|财新|第一财经|证券时报|'
    r'上海证券报|每日经济新闻|新浪财经|网易科技|腾讯科技|钛媒体|雷锋网|机器之心)'
)
# 修饰词
DECOR_PAT = re.compile(r'(重磅|独家|首发|刚刚|突发|最新|快讯|深度|专访|内幕)')
# 传闻性表述 → 降置信度
RUMOR_PAT = re.compile(r'(据悉|或将|传|知情人士|市场传言|疑似|据传)')

CONF_RANK = {'high': 0, 'mid': 1, 'low': 2}
SENT_RANK = {'negative': 0, 'neutral': 1, 'positive': 2}


def norm_url(u):
    if not u:
        return ''
    u = re.sub(r'[?#].*$', '', str(u))
    u = re.sub(r'^https?://', '', u)
    u = re.sub(r'^m\.', '', u)
    return u.rstrip('/')


def norm_title(t):
    if not t:
        return ''
    t = MEDIA_PAT.sub('', str(t))
    t = DECOR_PAT.sub('', t)
    t = re.sub(r'[\s\|\-—－【】\[\]（）()《》「」“”"\'’,，。.、:：!！?？~·]', '', t)
    return t


def sim(a, b):
    return SequenceMatcher(None, a, b).ratio()


def parse_date(d):
    try:
        return datetime.date.fromisoformat(str(d))
    except Exception:
        return None


def better(a, b):
    """返回更该保留的那条"""
    ka = (CONF_RANK.get(a.get('confidence'), 3),
          parse_date(a.get('date')) or datetime.date.max,
          -len(str(a.get('title', ''))))
    kb = (CONF_RANK.get(b.get('confidence'), 3),
          parse_date(b.get('date')) or datetime.date.max,
          -len(str(b.get('title', ''))))
    return a if ka <= kb else b


def dedup(items, threshold=0.75):
    merged = []          # [{item, dup_count}]
    log = []

    for it in items:
        nu = norm_url(it.get('url'))
        nt = norm_title(it.get('title'))
        d = parse_date(it.get('date'))
        cls = it.get('signal_class')
        tgt = it.get('target')

        hit = None
        for slot in merged:
            ex = slot['item']
            # 第 1 层 URL
            if nu and nu == norm_url(ex.get('url')):
                hit = slot
                break
            # 第 2 层 标题相似
            if nt and sim(nt, norm_title(ex.get('title'))) >= threshold:
                hit = slot
                break
            # 第 3 层 事件（judicial 跳过）
            if cls and cls != 'judicial' and cls == ex.get('signal_class') \
                    and tgt and tgt == ex.get('target'):
                de = parse_date(ex.get('date'))
                if d and de and abs((d - de).days) <= 2:
                    hit = slot
                    break

        if hit:
            keep = better(hit['item'], it)
            dropped = it if keep is hit['item'] else hit['item']
            hit['item'] = keep
            hit['dup'] += 1
            log.append((dropped.get('title'), keep.get('title')))
        else:
            merged.append({'item': it, 'dup': 0})

    out = []
    for slot in merged:
        x = dict(slot['item'])
        if slot['dup'] >= 4:
            note = x.get('note')
            tag = f'多家媒体转载（另有 {slot["dup"]} 条）'
            x['note'] = f'{note}；{tag}' if note else tag
        out.append(x)

    out.sort(key=lambda i: (SENT_RANK.get(i.get('sentiment'), 1),
                            CONF_RANK.get(i.get('confidence'), 3),
                            -(parse_date(i.get('date')) or datetime.date.min).toordinal()))
    return out, log


def flag_rumor(items):
    """传闻性表述降为 low"""
    n = 0
    for it in items:
        if RUMOR_PAT.search(str(it.get('title', ''))) and it.get('confidence') != 'low':
            it['confidence'] = 'low'
            note = it.get('note')
            tag = '含传闻性表述，已降置信度'
            it['note'] = f'{note}；{tag}' if note else tag
            n += 1
    return n


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    src = yaml.safe_load(open(sys.argv[1], encoding='utf-8')) or []
    if isinstance(src, dict):
        src = src.get('items') or []

    nr = flag_rumor(src)
    out, log = dedup(src)

    if '--report' in sys.argv:
        print(f'输入 {len(src)} 条 → 输出 {len(out)} 条（合并 {len(src)-len(out)} 条）')
        if nr:
            print(f'传闻性表述降级：{nr} 条')
        for dropped, kept in log:
            print(f'  合并  {str(dropped)[:40]}\n    ->  {str(kept)[:40]}')
    else:
        print(yaml.safe_dump(out, allow_unicode=True, sort_keys=False))
