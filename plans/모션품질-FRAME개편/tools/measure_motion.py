#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""움직임 계측기 — 영상이 「얼마나 움직이는지」를 재생된 프레임으로 잰다.

왜 있는가: 모션그래픽 실습 키트의 점검표는 움직임이 「있는지」만 보고 「얼마나 큰지」를 재지 않았다.
정지 화면으로만 판정한 시험이 정적인 결과를 전부 통과시켰다(plans/모션품질-FRAME개편/PLAN.md §2).
이 도구는 그 구멍을 막는 강사·제작자용 잣대다. 참가자 키트에는 들어가지 않는다.

쓰는 법(저장소 루트에서):
  python plans/모션품질-FRAME개편/tools/measure_motion.py html <영상.html> --seconds 10 --name E1
  python plans/모션품질-FRAME개편/tools/measure_motion.py mp4  <영상.mp4>  --name ref --ffmpeg <ffmpeg.exe>

  html 모드: 영상_틀.html 기반 파일을 주소 끝 ?t=<초> 로 멈춰 가며 크롬 헤드리스로 촬영한다(초당 --fps 장).
  mp4  모드: ffmpeg로 같은 간격의 프레임을 뽑는다. 이 PC에는 PATH에 ffmpeg가 없어 --ffmpeg 로 경로를 준다.

재는 것(초당 5장 · 270px 너비로 줄인 회색 프레임 기준):
  meanDiff   이웃한 두 프레임의 밝기 차 평균(0~255). 클수록 많이 움직인다.
  static%    차가 0.15 미만인 구간의 비율. 클수록 멈춰 있는 시간이 길다.
  maxArea%   한 번에 바뀐 화면 면적의 최댓값(밝기 12 넘게 바뀐 화소 비율).
  bigChanges 화면의 30% 이상이 한 번에 바뀐 횟수. 장면이 통째로 바뀌는 전환의 대리 지표다.

판정(PLAN.md §3-3에서 미리 고정한 선 · 같은 모드끼리만 비교한다):
  meanDiff < --static-line  → 정적
  meanDiff >= --dynamic-line → 동적
  그 사이                    → 보류
  프레임이 2장 미만이거나 전부 같은 그림이면 「미판정」이다(통과가 아니다). 종료코드 2.

출력은 RESULT 한 줄과 비교 시트 PNG 경로다. 결과물은 tmp/motion-meter/<이름>/ 에만 쓴다.
필요: Pillow, 크롬(html 모드). 값은 --fps 에 따라 달라지므로 비교할 때는 같은 fps로 잰다.
"""
import argparse
import os
import shutil
import subprocess
import sys

from PIL import Image, ImageChops, ImageStat

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]
BACKSLASH = chr(92)


def find_chrome(given):
    for p in ([given] if given else []) + CHROME_CANDIDATES:
        if p and os.path.exists(p):
            return p
    sys.exit('크롬을 찾지 못했다. --chrome 으로 경로를 준다.')


def capture_html(args, out):
    chrome = find_chrome(args.chrome)
    src = os.path.abspath(args.path)
    if args.no_copy:
        page = src
    else:  # 한글 경로를 피하려고 한 파일을 복사해 연다(틀 기반 영상은 한 파일이다)
        page = os.path.join(out, 'in.html')
        shutil.copyfile(src, page)
    url = 'file:///' + page.replace(BACKSLASH, '/')
    w, h = args.size.lower().split('x')
    n = int(round(args.seconds * args.fps))
    shots = []
    for i in range(n + 1):
        t = i / args.fps
        p = os.path.join(out, 'f%04d.png' % i)
        if not (args.reuse and os.path.exists(p)):
            subprocess.run([chrome, '--headless=new', '--disable-gpu', '--hide-scrollbars',
                            '--window-size=%s,%s' % (w, h), '--virtual-time-budget=1200',
                            '--screenshot=' + p, '%s?t=%.2f' % (url, t)],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)
        if os.path.exists(p):
            shots.append(p)
    return shots


def capture_mp4(args, out):
    ff = args.ffmpeg
    if not ff or not os.path.exists(ff):
        sys.exit('mp4 모드는 --ffmpeg <ffmpeg.exe> 가 필요하다(이 PC는 PATH에 ffmpeg가 없다).')
    tmp_in = os.path.join(out, 'in.mp4')  # 한글 경로 회피
    shutil.copyfile(os.path.abspath(args.path), tmp_in)
    for f in os.listdir(out):
        if f.startswith('f') and f.endswith('.png'):
            os.remove(os.path.join(out, f))
    subprocess.run([ff, '-v', 'error', '-y', '-i', tmp_in, '-vf', 'scale=-2:480',
                    '-r', str(args.fps), os.path.join(out, 'f%04d.png')],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)
    return sorted(os.path.join(out, f) for f in os.listdir(out) if f.startswith('f') and f.endswith('.png'))


def main():
    try:  # Windows 콘솔에서 한글 판정 글자가 깨지지 않게
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    ap = argparse.ArgumentParser(description='움직임 계측기')
    ap.add_argument('mode', choices=['html', 'mp4'])
    ap.add_argument('path')
    ap.add_argument('--name', required=True, help='결과 폴더 이름(영문 권장)')
    ap.add_argument('--seconds', type=float, default=10.0, help='html 모드에서 잴 길이(초)')
    ap.add_argument('--fps', type=float, default=5.0, help='초당 촬영 수(비교는 같은 값끼리)')
    ap.add_argument('--size', default='1080x1920', help='html 모드 창 크기. 가로 영상은 1920x1080')
    ap.add_argument('--chrome')
    ap.add_argument('--ffmpeg')
    ap.add_argument('--out', default=os.path.join(ROOT, 'tmp', 'motion-meter'))
    ap.add_argument('--no-copy', action='store_true', help='html을 복사하지 않고 제자리에서 연다(곁에 딸린 파일이 있을 때)')
    ap.add_argument('--reuse', action='store_true', help='이미 찍은 프레임은 다시 찍지 않는다')
    ap.add_argument('--static-line', type=float, default=1.0)
    ap.add_argument('--dynamic-line', type=float, default=2.0)
    args = ap.parse_args()

    out = os.path.join(args.out, args.name)
    os.makedirs(out, exist_ok=True)
    shots = capture_html(args, out) if args.mode == 'html' else capture_mp4(args, out)

    small = []
    for p in shots:
        im = Image.open(p).convert('RGB')
        im.thumbnail((480, 480))
        small.append(im)
    if len(small) < 2:
        print('RESULT name=%s mode=%s shots=%d verdict=미판정(프레임 2장 미만 — 촬영 실패)' % (args.name, args.mode, len(small)))
        sys.exit(2)

    gray = [im.convert('L') for im in small]
    diffs = [ImageStat.Stat(ImageChops.difference(a, b)).mean[0] for a, b in zip(gray, gray[1:])]
    area = [ImageStat.Stat(ImageChops.difference(a, b).point(lambda v: 255 if v > 12 else 0)).mean[0] / 255 * 100
            for a, b in zip(gray, gray[1:])]
    mean = sum(diffs) / len(diffs)
    static = 100.0 * sum(1 for x in diffs if x < 0.15) / len(diffs)
    big = sum(1 for x in area if x >= 30.0)

    if max(diffs) == 0:
        verdict = '미판정(모든 프레임이 같다 — ?t= 가 듣지 않거나 촬영 실패)'
        code = 2
    elif mean < args.static_line:
        verdict, code = '정적', 0
    elif mean >= args.dynamic_line:
        verdict, code = '동적', 0
    else:
        verdict, code = '보류', 0

    step = max(1, int(round(args.fps)))
    pick = small[::step][:24]
    cols = min(12, len(pick))
    w, h = pick[0].size
    rows = (len(pick) + cols - 1) // cols
    sheet = Image.new('RGB', (w * cols, h * rows), 'white')
    for i, im in enumerate(pick):
        sheet.paste(im, ((i % cols) * w, (i // cols) * h))
    if sheet.width > 2000:
        sheet = sheet.resize((2000, int(sheet.height * 2000 / sheet.width)))
    sheet_path = os.path.join(out, 'sheet.png')
    sheet.save(sheet_path)

    print('RESULT name=%s mode=%s fps=%g shots=%d pairs=%d meanDiff=%.2f static%%=%.0f meanArea%%=%.2f maxArea%%=%.1f bigChanges=%d verdict=%s'
          % (args.name, args.mode, args.fps, len(small), len(diffs), mean, static, sum(area) / len(area), max(area), big, verdict))
    print('SHEET ' + sheet_path)
    sys.exit(code)


if __name__ == '__main__':
    main()
