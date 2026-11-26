# -*- coding: utf-8 -*-
"""校验卖点与主图计划：结构、字数、违禁词、双向覆盖、槽位区间。

用法：
    python check_output.py output.json
    python check_output.py output.json --platform jd
    python check_output.py output.json --min-images 4 --max-images 5 --max-point 18

退出码：0 通过，1 存在错误，2 文件或格式无法读取。
"""
import argparse
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

CONFIG_PATH = Path(__file__).resolve().parents[1] / 'references' / 'platform-config.json'
FALLBACK = {'title_max': 30, 'badge_max': 10, 'point_max': 20, 'image_min': 4, 'image_max': 9}

REQUIRED_KEYS = ['sku_id', 'features', 'selling_points', 'image_plan', 'title', 'badge']

BANNED_TERMS = [
    '最好', '最佳', '最优', '最强', '最低', '最高', '最大', '最便宜', '最先进', '最流行',
    '第一', '唯一', '首个', '独家', '顶级', '顶尖', '极致', '极品', '国家级', '世界级',
    '全网最低', '绝无仅有', '史无前例', '万能', '100%', '百分百', '永久', '彻底',
    '治疗', '根治', '疗效', '药到病除', '消炎', '杀菌', '无毒无害', '无副作用', '防癌',
    '正品保证', '官方授权', '原厂', '原单', '专柜同款', '进口', '专利',
]
PRICE_TERMS = ['原价', '划线价', '到手价', '历史最低价', '限时秒杀', '买一送一']
COMFORT_TERMS = ['不累', '不磨脚', '硌脚', '舒适', '轻便', '软底']
LEVELS = ('P0', 'P1', 'P2')


def count_chars(text):
    return len(re.sub(r'\s', '', text))


def scan_terms(text, terms):
    return [t for t in terms if t in text]


def load_limits(platform, args):
    limits = dict(FALLBACK)
    if platform:
        try:
            with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
                cfg = json.load(f)
            preset = cfg.get(platform) or cfg.get('default') or {}
            for k in ('title_max', 'badge_max', 'point_max', 'image_min', 'image_max'):
                if k in preset:
                    limits[k] = preset[k]
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print('[警告] 平台配置读取失败，使用默认值：' + str(e))
    for k in ('title_max', 'badge_max', 'point_max', 'image_min', 'image_max'):
        v = getattr(args, k)
        if v is not None:
            limits[k] = v
    return limits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('path', help='待校验的 JSON 文件')
    ap.add_argument('--platform', help='平台键：jd / taobao / douyin / pdd / default')
    ap.add_argument('--min-images', dest='image_min', type=int)
    ap.add_argument('--max-images', dest='image_max', type=int)
    ap.add_argument('--max-title', dest='title_max', type=int)
    ap.add_argument('--max-point', dest='point_max', type=int)
    ap.add_argument('--max-badge', dest='badge_max', type=int)
    args = ap.parse_args()

    try:
        with open(args.path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except FileNotFoundError:
        print('无法读取：文件不存在 -> ' + args.path)
        return 2
    except json.JSONDecodeError as e:
        print('无法解析 JSON：' + str(e))
        return 2

    limits = load_limits(args.platform or data.get('platform_key'), args)
    errors = []
    warnings = []

    for k in REQUIRED_KEYS:
        if k not in data:
            errors.append('缺少字段：' + k)

    points = data.get('selling_points') or []
    images = data.get('image_plan') or []
    slots = data.get('image_slots') or {}
    lo = slots.get('min', limits['image_min'])
    hi = slots.get('max', limits['image_max'])

    if len(points) < 3:
        errors.append('卖点少于 3 条，当前 %d 条' % len(points))
    if len(points) > 10:
        warnings.append('卖点 %d 条，超过 10 条通常说明没做完取舍' % len(points))

    sp_ids = []
    for i, p in enumerate(points):
        sid = (p.get('id') or '').strip()
        if not sid:
            errors.append('第 %d 条卖点缺少 id' % (i + 1))
        elif sid in sp_ids:
            errors.append('卖点 id 重复：' + sid)
        else:
            sp_ids.append(sid)
        text = (p.get('text') or '').strip()
        if not text:
            errors.append('卖点 %s 文本为空' % sid)
            continue
        if not (p.get('evidence') or '').strip():
            errors.append('卖点 %s 缺少证据字段：%s' % (sid, text))
        level = p.get('level')
        if level not in LEVELS:
            errors.append('卖点 %s 的 level 必须是 P0/P1/P2，当前 %s' % (sid, level))
        n = count_chars(text)
        if n > limits['point_max']:
            errors.append('卖点 %s 超字数（%d > %d）：%s' % (sid, n, limits['point_max'], text))
        declared = p.get('chars')
        if declared is not None and declared != n:
            warnings.append('卖点 %s 的 chars 填写 %s，实际 %d' % (sid, declared, n))
        hit = scan_terms(text, BANNED_TERMS)
        if hit:
            errors.append('卖点 %s 命中违禁词 %s：%s' % (sid, '/'.join(hit), text))
        hit = scan_terms(text, PRICE_TERMS)
        if hit:
            errors.append('卖点 %s 出现价格表述 %s：%s' % (sid, '/'.join(hit), text))
        hit = scan_terms(text, COMFORT_TERMS)
        if hit:
            warnings.append('卖点 %s 含舒适度表述 %s，确认有证据支撑：%s' % (sid, '/'.join(hit), text))
        refs = p.get('image_refs') or []
        if not refs:
            errors.append('卖点 %s 没有绑定任何主图（image_refs 为空）' % sid)
        for r in refs:
            if r not in [img.get('image_id') for img in images]:
                errors.append('卖点 %s 引用了不存在的主图：%s' % (sid, r))

    p0 = [p.get('id') for p in points if p.get('level') == 'P0']
    if len(p0) > 3:
        errors.append('P0 卖点 %d 条，超过 3 条会分散主图重心' % len(p0))

    img_ids = []
    orders = []
    for i, img in enumerate(images):
        iid = (img.get('image_id') or '').strip()
        if not iid:
            errors.append('第 %d 张主图缺少 image_id' % (i + 1))
        elif iid in img_ids:
            errors.append('主图 id 重复：' + iid)
        else:
            img_ids.append(iid)
        order = img.get('order')
        if not isinstance(order, int):
            errors.append('主图 %s 的 order 必须是整数' % iid)
        elif order in orders:
            errors.append('主图 order 重复：%d' % order)
        else:
            orders.append(order)
        primary = (img.get('primary_sp') or '').strip()
        if not primary:
            errors.append('主图 %s 没有 primary_sp，等于没有主打卖点' % iid)
        elif primary not in sp_ids:
            errors.append('主图 %s 的 primary_sp 不存在：%s' % (iid, primary))
        support = img.get('support_sp') or []
        if len(support) > 2:
            errors.append('主图 %s 辅助卖点 %d 条，最多 2 条' % (iid, len(support)))
        weighted = len(support) + (1 if primary else 0)
        if weighted > 3:
            errors.append('主图 %s 承载 %d 个卖点，超过 3 个会互相削弱' % (iid, weighted))
        for s in support:
            if s not in sp_ids:
                errors.append('主图 %s 的 support_sp 不存在：%s' % (iid, s))
        if not (img.get('proves') or []):
            errors.append('主图 %s 的 proves 为空，无法回溯证明关系' % iid)
        if primary and not (img.get('view') and img.get('scene')):
            warnings.append('主图 %s 未写全 view 或 scene，视觉策划模型无法直接执行' % iid)

    for iid in img_ids:
        cur = [img for img in images if img.get('image_id') == iid][0]
        linked = cur.get('primary_sp') or ''
        if not any(iid in (p.get('image_refs') or []) for p in points):
            errors.append('主图 %s 没有被任何卖点引用，双向映射不一致' % iid)
        for s in cur.get('support_sp') or []:
            sp = next((p for p in points if p.get('id') == s), None)
            if sp and iid not in (sp.get('image_refs') or []):
                errors.append('主图 %s 作为 %s 的辅助图，但卖点未回写 image_refs' % (iid, s))

    dup = [s for s in set(x.get('primary_sp') for x in images if x.get('primary_sp'))
           if sum(1 for x in images if x.get('primary_sp') == s) > 2]
    for s in dup:
        errors.append('卖点 %s 作为主打出现在超过 2 张主图，疑似硬凑角度' % s)

    for p in points:
        if p.get('level') == 'P0' and p.get('id') not in [x.get('primary_sp') for x in images]:
            errors.append('P0 卖点 %s 没有任何一张主图以它为主打' % p.get('id'))

    if len(images) < lo:
        errors.append('主图 %d 张，少于槽位下限 %d' % (len(images), lo))
    if len(images) > hi:
        errors.append('主图 %d 张，超过槽位上限 %d' % (len(images), hi))
    if orders and sorted(orders) != list(range(1, len(orders) + 1)):
        errors.append('主图 order 不是从 1 开始的连续序号：%s' % orders)

    if len(images) > 0 and len(points) > len(images) * 3:
        warnings.append('卖点 %d 条对应 %d 张图，密度偏高，考虑合并或砍 P2' % (len(points), len(images)))

    title = (data.get('title') or '').strip()
    if title:
        n = count_chars(title)
        if n > limits['title_max']:
            errors.append('标题超字数（%d > %d）' % (n, limits['title_max']))
        hit = scan_terms(title, BANNED_TERMS)
        if hit:
            errors.append('标题命中违禁词 %s' % '/'.join(hit))
        hit = scan_terms(title, PRICE_TERMS)
        if hit:
            errors.append('标题出现价格表述 %s' % '/'.join(hit))
    else:
        warnings.append('标题为空')

    badge = (data.get('badge') or '').strip()
    if badge:
        n = count_chars(badge)
        if n > limits['badge_max']:
            errors.append('角标超字数（%d > %d）' % (n, limits['badge_max']))
        hit = scan_terms(badge, BANNED_TERMS)
        if hit:
            errors.append('角标命中违禁词 %s' % '/'.join(hit))

    for i, f in enumerate(data.get('features') or []):
        if f.get('confidence') == 'low':
            warnings.append('特征 %d 置信度为 low，不应进入卖点：%s' % (i + 1, f.get('feature', '')))
        if not (f.get('evidence') or '').strip():
            errors.append('特征 %d 缺少证据位置' % (i + 1))

    print('检查文件：' + args.path)
    print('平台：%s 槽位：%d 至 %d 张；实际卖点 %d 条、主图 %d 张' % (
        args.platform or data.get('platform_key') or 'default', lo, hi, len(points), len(images)))
    for w in warnings:
        print('[警告] ' + w)
    for e in errors:
        print('[错误] ' + e)
    if errors:
        print('结论：不通过，共 %d 项错误、%d 项警告' % (len(errors), len(warnings)))
        return 1
    print('结论：通过，%d 项警告' % len(warnings))
    return 0


if __name__ == '__main__':
    sys.exit(main())
