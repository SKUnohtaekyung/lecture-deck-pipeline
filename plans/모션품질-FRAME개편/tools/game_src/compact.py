# 읽기 좋은 원본(src_틀.html)의 틀 스크립트에서 구두점 옆 공백 · 들여쓰기 · 빈 줄을 걷고
# 이름 없는 function 을 화살표 함수로 바꿔 게임_틀.html 을 만든다(틀 48KB 이하 목표).
import re
import sys

P = set('=+-*/<>!&|?:,;(){}[]')
BS = chr(92)
NL = chr(10)


def compact_js(js):
    out = []
    i = 0
    n = len(js)
    while i < n:
        c = js[i]
        if c in '\'"':
            j = i + 1
            while js[j] != c:
                j += 2 if js[j] == BS else 1
            out.append(js[i:j + 1])
            i = j + 1
            continue
        if js.startswith('/*', i):
            j = js.index('*/', i) + 2
            out.append(js[i:j])
            i = j
            continue
        if c == NL:
            while out and out[-1] == ' ':
                out.pop()
            out.append(NL)
            i += 1
            while i < n and js[i] == ' ':
                i += 1
            continue
        if c == ' ':
            j = i
            while j < n and js[j] == ' ':
                j += 1
            a = out[-1][-1] if out else NL
            b = js[j] if j < n else NL
            keep = not (a in P or b in P or b == NL) or (a in '+-' and b in '+-') or (a == '/' and b in '/*')
            if keep:
                out.append(' ')
            i = j
            continue
        out.append(c)
        i += 1
    r = ''.join(out)
    while NL + NL in r:
        r = r.replace(NL + NL, NL)
    pat = '(?<![' + BS + 'w$])function' + BS + '(([^)]*)' + BS + ')' + BS + '{'
    return re.sub(pat, lambda m: '(' + m.group(1) + ')=>{', r)


src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
a = s.index('<script>' + NL + '(function () {')
b = s.index('})();' + NL + '</script>') + 5
s = s[:a] + compact_js(s[a:b]) + s[b:]
open(dst, 'w', encoding='utf-8', newline=NL).write(s)
print(len(s.encode('utf-8')))
