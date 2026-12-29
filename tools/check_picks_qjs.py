# -*- coding: utf-8 -*-
"""QuickJS 로 app/src/main/assets/index.html 의 실제 JS 함수(computeDailyPicks·buildDailyPicks)를
   추출해 todayKST=2026-12-29 기준 오늘의 픽을 검증한다."""
import re, json, sys, quickjs

html = open('app/src/main/assets/index.html', encoding='utf-8').read()
js_all = re.search(r'<script[^>]*>(.*?)</script>', html, re.S).group(1)


def grab_array(name):
    m = re.search(r'(?:let|const)\s+' + name + r'\s*=\s*\[', js_all)
    i = m.end() - 1
    depth = 0
    j = i
    instr = None
    esc = False
    while j < len(js_all):
        c = js_all[j]
        if instr:
            if esc:
                esc = False
            elif c == '\\':
                esc = True
            elif c == instr:
                instr = None
        else:
            if c in '"\'`':
                instr = c
            elif c == '[':
                depth += 1
            elif c == ']':
                depth -= 1
                if depth == 0:
                    break
        j += 1
    return js_all[i:j + 1]


def grab_func(name):
    m = re.search(r'function\s+' + name + r'\s*\(', js_all)
    i = m.start()
    j = js_all.index('{', m.end() - 1)
    depth = 0
    k = j
    instr = None
    esc = False
    while k < len(js_all):
        c = js_all[k]
        if instr:
            if esc:
                esc = False
            elif c == '\\':
                esc = True
            elif c == instr:
                instr = None
        else:
            if c in '"\'`':
                instr = c
            elif c == '{':
                depth += 1
            elif c == '}':
                depth -= 1
                if depth == 0:
                    return js_all[i:k + 1]
        k += 1
    raise ValueError(name)


funcs = ['parseDateOnly', 'ddayOf', 'pickGroupOf', 'pickScoreOf', 'pickTagOf', 'pickToneOf',
         'pickTitleOf', 'pickLineOf', 'pickTokens', 'parsePickDate', 'pickExpiredByDate', 'findItemForPick',
         'pickFromItemRow', 'pickFromCurated', 'computeDailyPicks', 'buildDailyPicks']
parts = ['const DAY_MS = 86400000;', 'const WEEKDAY = "일월화수목금토";',
         'const BLOG_HOME = "https://gamebebe.tistory.com/";',
         'const PICK_LIMIT = 6;', 'const PICK_PER_GROUP = 2;',
         'const PICK_GROUPS = { game: "game", anime: "anime", drama: "screen", movie: "screen", music: "music" };',
         'const PICK_STOPWORDS = { "에픽": 1, "무료": 1 };',
         'let ITEMS = ' + grab_array('ITEMS') + ';',
         'const PICKS = ' + grab_array('PICKS') + ';',
         'function normText(s){ return String(s === undefined || s === null ? "" : s).toLowerCase().replace(/\\s+/g, ""); }',
         'function todayKST(){ return Date.UTC(2026, 11, 29); }']
for f in funcs:
    parts.append(grab_func(f))
parts.append('''
const rows = computeDailyPicks(ITEMS);
const built = buildDailyPicks(PICKS);
const jan = ITEMS.find(i => i.id === 'jan_2027_movies');
const janD = jan ? ddayOf(jan) : null;
JSON.stringify({
  n: ITEMS.length,
  rows: rows.map(r => ({id: r.item.id, score: r.score, group: r.group, state: r.d.state, toStart: r.d.toStart, toEnd: r.d.toEnd})),
  built: built.map(p => ({id: p.id, tone: p.tone, tag: p.tag, title: p.title, url: p.url})),
  jan: jan ? {d: janD, imageUrl: jan.imageUrl, blogUrl: jan.blogUrl} : null
});
''')
ctx = quickjs.Context()
res = ctx.eval('\n'.join(parts))
out = json.loads(res)
print(json.dumps(out, ensure_ascii=False, indent=1))
