import React from 'react';
import {
  AbsoluteFill,
  Easing,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import {loadFont} from '@remotion/fonts';

// 「오늘 만들 영상」 — 약 20초 · 1920×1080 · 30fps
// 장면: S1 제목(0~3.5s) · S2 스택→시간선(3.5~12s) · S3 예시 3컷(12~17.4s) · S4 마무리(17.4~20.7s)

const C = {
  ink: '#0C1410',
  black: '#0A0D0B',
  paper: '#F1F3F0',
  card: '#DCE3DE',
  mint: '#43E39A',
  deep: '#0F3B2C',
  sub: '#B4C6BC', // 어두운 바탕 위 보조 글자
  sage: '#9FB3A8',
};

const FONT = 'PretendardTV';
loadFont({
  family: FONT,
  url: staticFile('PretendardVariable.woff2'),
  weight: '100 900',
  format: 'woff2',
});

export const FPS = 30;
export const DURATION = 620;

const W = 1920;
const H = 1080;

// 장면 경계(프레임)
const T = {
  beat1: 12, // 검정 → 종이 (글 없음)
  beat2: 24, // 종이 → 검정, 제목
  barWipe: 88, // 검정 → 종이 막대 전환 시작
  s2: 104,
  drops: [112, 142, 172, 202],
  phaseB: 256,
  expand: 340,
  s3: 360,
  cut2: 414,
  cut3: 468,
  beat3: 522, // 종이 비트 (글 없음)
  s4: 532,
  end: 620,
};

const CL = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'};
const E_OUT = Easing.bezier(0.16, 0.84, 0.24, 1);
const E_MOVE = Easing.bezier(0.65, 0, 0.2, 1);
const E_IN = Easing.bezier(0.6, 0, 0.9, 0.4);

const lerp = (f, [a, b], [x, y], easing = E_OUT) =>
  interpolate(f, [a, b], [x, y], {...CL, easing});

const sp = (f, at, fps, config = {damping: 14, stiffness: 170}) =>
  spring({frame: f - at, fps, config});

const txt = {
  position: 'absolute',
  fontFamily: `${FONT}, sans-serif`,
  fontFeatureSettings: '"tnum"',
  whiteSpace: 'nowrap',
  lineHeight: 1,
  margin: 0,
};

const abs = {position: 'absolute'};

// ─── 공통 요소 ──────────────────────────────────────────────

// 가는 격자 + 눈금자(편집 화면 느낌)
const Grid = ({frame, start = -60, color, cell = 60}) => {
  const p = lerp(frame, [start, start + 16], [0, 1]);
  const lines = [];
  for (let x = cell, i = 1; x < W; x += cell, i++) {
    const strong = i % 4 === 0;
    lines.push(
      <line
        key={`v${i}`}
        x1={x}
        y1={0}
        x2={x}
        y2={H * p}
        stroke={color}
        strokeOpacity={strong ? 1 : 0.5}
        strokeWidth={1}
      />
    );
  }
  for (let y = cell, j = 1; y < H; y += cell, j++) {
    const strong = j % 4 === 0;
    lines.push(
      <line
        key={`h${j}`}
        x1={0}
        y1={y}
        x2={W * p}
        y2={y}
        stroke={color}
        strokeOpacity={strong ? 1 : 0.5}
        strokeWidth={1}
      />
    );
  }
  // 눈금자: 위 · 왼쪽 가장자리
  for (let x = 0, k = 0; x <= W * p; x += 15, k++) {
    const len = k % 4 === 0 ? 18 : 8;
    lines.push(<line key={`rt${k}`} x1={x} y1={0} x2={x} y2={len} stroke={color} strokeWidth={1.5} />);
  }
  for (let y = 0, k = 0; y <= H * p; y += 15, k++) {
    const len = k % 4 === 0 ? 18 : 8;
    lines.push(<line key={`rl${k}`} x1={0} y1={y} x2={len} y2={y} stroke={color} strokeWidth={1.5} />);
  }
  return (
    <svg width={W} height={H} style={{...abs, left: 0, top: 0}}>
      {lines}
    </svg>
  );
};

// 교차점 표식(+)
const Cross = ({x, y, color, s = 1, size = 28}) => (
  <div style={{...abs, left: x - size / 2, top: y - size / 2, width: size, height: size, transform: `scale(${s})`}}>
    <div style={{...abs, left: size / 2 - 1, top: 0, width: 2, height: size, background: color}} />
    <div style={{...abs, top: size / 2 - 1, left: 0, height: 2, width: size, background: color}} />
  </div>
);

// 마스크 안에서 올라오는 글자 (inP: 0→1 등장, outP: 0→1 위로 퇴장)
const Rise = ({inP, outP = 0, children, style}) => (
  <span style={{display: 'inline-block', overflow: 'hidden', verticalAlign: 'top', paddingBottom: '0.1em', ...style}}>
    <span style={{display: 'inline-block', transform: `translateY(${(1 - inP) * 112 - outP * 112}%)`}}>
      {children}
    </span>
  </span>
);

// 막대가 앞장서며 글자를 드러내는 와이프
const Wipe = ({frame, at, dur = 12, outAt = null, style, bar = C.mint, children}) => {
  const p = lerp(frame, [at, at + dur], [0, 1], E_MOVE);
  const barOp = frame < at ? 0 : lerp(frame, [at + dur, at + dur + 5], [1, 0]);
  const q = outAt == null ? 0 : lerp(frame, [outAt, outAt + 8], [0, 1], E_IN);
  return (
    <div style={{...txt, ...style}}>
      <div style={{clipPath: `inset(-12% ${(1 - p) * 100 + q * 0}% -12% ${q * 100}%)`}}>{children}</div>
      <div
        style={{
          ...abs,
          top: '6%',
          bottom: '-4%',
          left: `calc(${p * 100}% - 10px)`,
          width: 20,
          background: bar,
          opacity: barOp,
        }}
      />
    </div>
  );
};

const Timecode = ({frame, color}) => {
  const s = Math.floor(frame / FPS);
  const f = frame % FPS;
  const pad = (n) => String(n).padStart(2, '0');
  return (
    <div style={{...txt, right: 96, top: 60, fontSize: 40, fontWeight: 600, color, letterSpacing: '0.02em'}}>
      00:{pad(s)}:{pad(f)}
    </div>
  );
};

// ─── 배경색 ────────────────────────────────────────────────
const bgAt = (f) => {
  if (f < T.beat1) return C.black;
  if (f < T.beat2) return C.paper;
  if (f < T.s2) return C.black; // 막대 전환은 위에 덮어 그림
  if (f < T.s3) return C.paper; // 확장 전환은 위에 덮어 그림
  if (f < T.cut2) return C.black;
  if (f < T.cut3) return C.paper;
  if (f < T.beat3) return C.deep;
  if (f < T.s4) return C.paper;
  return C.black;
};

// ─── S1-a: 글 없는 비트 두 컷 ──────────────────────────────
const BeatRing = ({frame, fps}) => {
  const s = sp(frame, 0, fps, {damping: 12, stiffness: 190});
  const ring = interpolate(s, [0, 1], [0.35, 1]);
  const lineP = lerp(frame, [0, 9], [0, 1]);
  return (
    <AbsoluteFill>
      <Grid frame={frame} start={-4} color="rgba(241,243,240,0.13)" />
      <div style={{...abs, left: 0, top: H / 2 - 1, width: W * lineP, height: 2, background: C.mint}} />
      <div style={{...abs, left: W / 2 - 1, top: 0, width: 2, height: H * lineP, background: C.mint}} />
      <div
        style={{
          ...abs,
          left: W / 2 - 330,
          top: H / 2 - 330,
          width: 660,
          height: 660,
          borderRadius: '50%',
          border: `86px solid ${C.paper}`,
          boxSizing: 'border-box',
          transform: `scale(${ring})`,
        }}
      />
    </AbsoluteFill>
  );
};

const BeatShapes = ({frame, fps}) => {
  const items = [
    {x: 380, w: 340, h: 340, r: 170, c: C.ink},
    {x: 790, w: 340, h: 340, r: 84, c: C.ink},
    {x: 1200, w: 130, h: 340, r: 65, c: C.mint},
    {x: 1400, w: 130, h: 340, r: 65, c: C.ink},
  ];
  return (
    <AbsoluteFill>
      <Grid frame={frame} color="rgba(12,20,16,0.12)" />
      {items.map((it, i) => {
        const s = sp(frame, T.beat1 + i * 1.5, fps, {damping: 11, stiffness: 220});
        return (
          <div
            key={i}
            style={{
              ...abs,
              left: it.x,
              top: H / 2 - it.h / 2,
              width: it.w,
              height: it.h,
              borderRadius: it.r,
              background: it.c,
              transform: `translateY(${(1 - s) * 160}px) scale(${interpolate(s, [0, 1], [0.6, 1])})`,
              opacity: s > 0.02 ? 1 : 0,
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};

// ─── S1-b: 「오늘 만들 영상」 ─────────────────────────────
const TITLE = ['오', '늘', ' ', '만', '들', ' ', '영', '상'];
const TITLE_TOP = 360;
const TITLE_FS = 224;
const TITLE_H = Math.round(TITLE_FS * 1.12);

const TitleScene = ({frame, fps}) => {
  const guideP = lerp(frame, [T.beat2, T.beat2 + 12], [0, 1], E_MOVE);
  const guideOut = lerp(frame, [80, 90], [0, 1], E_IN);
  const boxesOut = lerp(frame, [62, 74], [1, 0]);
  const under = lerp(frame, [50, 62], [0, 1], E_MOVE);
  const underOut = lerp(frame, [80, 88], [0, 1], E_IN);
  const specIn = lerp(frame, [38, 50], [0, 1]);
  const specOut = lerp(frame, [84, 94], [0, 1], E_IN);
  let gi = -1;
  const crossS = sp(frame, T.beat2 + 4, fps, {damping: 12});
  return (
    <AbsoluteFill>
      <Grid frame={frame} color="rgba(241,243,240,0.16)" />
      {/* 기준선 */}
      {[TITLE_TOP, TITLE_TOP + TITLE_H].map((y, i) => (
        <div
          key={i}
          style={{
            ...abs,
            left: 0,
            top: y - 1,
            width: W,
            height: 2,
            background: C.mint,
            opacity: 0.85,
            transform: `scaleX(${guideP * (1 - guideOut)})`,
            transformOrigin: i === 0 ? 'left' : 'right',
          }}
        />
      ))}
      {[240, 1680].map((x) =>
        [TITLE_TOP, TITLE_TOP + TITLE_H].map((y) => (
          <Cross key={`${x}-${y}`} x={x} y={y} color={C.paper} s={crossS * (1 - guideOut)} />
        ))
      )}
      <div
        style={{
          ...abs,
          left: 0,
          top: TITLE_TOP,
          width: W,
          height: TITLE_H,
          display: 'flex',
          justifyContent: 'center',
          alignItems: 'stretch',
        }}
      >
        {TITLE.map((ch, idx) => {
          if (ch === ' ') return <span key={idx} style={{width: 72}} />;
          gi += 1;
          const i = gi;
          const boxP = lerp(frame, [T.beat2 + 2 + i * 1.5, T.beat2 + 12 + i * 1.5], [0, 1], E_MOVE);
          const shapeS = sp(frame, T.beat2 + 6 + i * 2, fps, {damping: 10, stiffness: 220});
          const shapeOut = lerp(frame, [33 + i * 2, 40 + i * 2], [0, 1], E_IN);
          const inP = lerp(frame, [34 + i * 2, 48 + i * 2], [0, 1]);
          const outP = lerp(frame, [80 + i * 1.5, 90 + i * 1.5], [0, 1], E_IN);
          const kind = i % 3;
          const sz = 104;
          return (
            <span
              key={idx}
              style={{
                position: 'relative',
                display: 'inline-block',
                overflow: 'hidden',
                padding: '0 10px',
                height: TITLE_H,
              }}
            >
              {/* 글자 상자 */}
              <span
                style={{
                  ...abs,
                  inset: 0,
                  border: '2px solid rgba(241,243,240,0.45)',
                  clipPath: `inset(${(1 - boxP) * 100}% 0 0 0)`,
                  opacity: boxesOut,
                }}
              />
              {/* 도형이 먼저 자리를 잡고 */}
              <span
                style={{
                  ...abs,
                  left: '50%',
                  top: '50%',
                  width: kind === 2 ? sz * 0.42 : sz,
                  height: sz,
                  marginLeft: kind === 2 ? -sz * 0.21 : -sz / 2,
                  marginTop: -sz / 2,
                  borderRadius: kind === 0 ? '50%' : kind === 1 ? 26 : 30,
                  background: i === 4 || i === 5 ? C.mint : C.card,
                  transform: `scale(${shapeS * (1 - shapeOut)})`,
                }}
              />
              {/* 글자가 마스크로 올라온다 */}
              <span
                style={{
                  display: 'inline-block',
                  fontFamily: `${FONT}, sans-serif`,
                  fontSize: TITLE_FS,
                  fontWeight: 800,
                  lineHeight: `${TITLE_H}px`,
                  color: C.paper,
                  letterSpacing: '-0.02em',
                  transform: `translateY(${(1 - inP) * 105 - outP * 105}%)`,
                }}
              >
                {ch}
              </span>
            </span>
          );
        })}
      </div>
      {/* 「영상」 밑줄 */}
      <div
        style={{
          ...abs,
          left: 1176,
          top: TITLE_TOP + TITLE_H + 18,
          width: 470,
          height: 16,
          borderRadius: 8,
          background: C.mint,
          transform: `scaleX(${under * (1 - underOut)})`,
          transformOrigin: underOut > 0 ? 'right' : 'left',
        }}
      />
      <div style={{...txt, left: 0, width: W, top: 720, textAlign: 'center'}}>
        <Rise inP={specIn} outP={specOut} style={{fontSize: 48, fontWeight: 700, color: C.mint}}>
          약 20초 · 1920×1080 · 나만의 소개 영상
        </Rise>
      </div>
    </AbsoluteFill>
  );
};

// 검정 → 종이 막대 전환
const BarWipe = ({frame}) => {
  const n = 8;
  const bw = W / n;
  return (
    <AbsoluteFill>
      {Array.from({length: n}).map((_, i) => {
        const p = lerp(frame, [T.barWipe + i, T.barWipe + i + 9], [0, 1], E_MOVE);
        return (
          <div
            key={i}
            style={{
              ...abs,
              left: i * bw - 1,
              top: 0,
              width: bw + 2,
              height: H,
              background: C.paper,
              transform: `scaleY(${p})`,
              transformOrigin: i % 2 ? 'bottom' : 'top',
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};

// ─── S2: 파일 스택 → 시간선 ───────────────────────────────
const SL = {x: 760, w: 1020, h: 140, gap: 16, bottom: 920};
const slabTop = (k) => SL.bottom - SL.h - k * (SL.h + SL.gap);
const STACK_TOP = slabTop(3);

const FILES = [
  {name: 'AGENTS.md', desc: '내가 정한 것', bg: C.ink, fg: C.paper, dc: C.sub, icon: 'rules'},
  {name: 'design.md', desc: '색 · 글자 · 움직임', bg: C.deep, fg: C.paper, dc: C.sub, icon: 'design'},
  {name: '장면표.md', desc: '장면 순서', bg: C.card, fg: C.ink, dc: '#33463C', icon: 'table'},
  {name: '영상.html', desc: '장면 그림', bg: C.black, fg: C.paper, dc: C.sub, icon: 'code', border: C.mint},
];

const SlabIcon = ({kind, frame, at, fps}) => {
  const s = (d) => sp(frame, at + d, fps, {damping: 12, stiffness: 200});
  const box = {...abs, left: 0, top: 0, width: 140, height: 84};
  if (kind === 'rules') {
    return (
      <div style={box}>
        {[0, 1, 2].map((r) => (
          <React.Fragment key={r}>
            <div style={{...abs, left: 0, top: 4 + r * 28, width: 20, height: 20, borderRadius: 5, background: C.mint, transform: `scale(${s(r * 2)})`}} />
            <div style={{...abs, left: 32, top: 9 + r * 28, width: [100, 78, 90][r], height: 10, borderRadius: 5, background: C.sub, transform: `scaleX(${s(r * 2 + 1)})`, transformOrigin: 'left'}} />
          </React.Fragment>
        ))}
      </div>
    );
  }
  if (kind === 'design') {
    return (
      <div style={box}>
        {[C.mint, C.paper, C.sage].map((c, r) => (
          <div key={r} style={{...abs, left: r * 34, top: 0, width: 30, height: 30, borderRadius: '50%', background: c, transform: `scale(${s(r * 2)})`}} />
        ))}
        <svg width={140} height={46} style={{...abs, left: 0, top: 40}}>
          <path
            d="M2 42 C 50 42, 70 4, 138 4"
            fill="none"
            stroke={C.mint}
            strokeWidth={6}
            strokeLinecap="round"
            strokeDasharray={160}
            strokeDashoffset={160 * (1 - Math.min(1, s(6)))}
          />
        </svg>
      </div>
    );
  }
  if (kind === 'table') {
    return (
      <div style={box}>
        {[0, 1, 2, 3, 4, 5].map((c) => (
          <div
            key={c}
            style={{
              ...abs,
              left: (c % 3) * 46,
              top: Math.floor(c / 3) * 42,
              width: 40,
              height: 36,
              borderRadius: 6,
              border: `4px solid ${C.ink}`,
              boxSizing: 'border-box',
              background: c === 0 ? C.ink : 'transparent',
              transform: `scale(${s(c)})`,
            }}
          />
        ))}
      </div>
    );
  }
  // code
  return (
    <svg width={140} height={84} style={box}>
      <g strokeLinecap="round" strokeLinejoin="round" fill="none" strokeWidth={9}>
        <path d="M34 14 L6 42 L34 70" stroke={C.mint} opacity={Math.min(1, s(0))} />
        <path d="M80 10 L60 74" stroke={C.paper} opacity={Math.min(1, s(2))} />
        <path d="M106 14 L134 42 L106 70" stroke={C.mint} opacity={Math.min(1, s(4))} />
      </g>
    </svg>
  );
};

// 장면 미리보기(시간선 위 6칸) — 글자 없이 도형만
const Thumb = ({kind}) => {
  const bg = [C.black, C.paper, C.deep, C.paper, C.black, C.black][kind];
  const inner = [];
  if (kind === 0) {
    // 노점
    for (let i = 0; i < 5; i++)
      inner.push(<div key={i} style={{...abs, left: 70 + i * 22, top: 30, width: 22, height: 34, borderRadius: '0 0 11px 11px', background: i % 2 ? C.paper : C.mint}} />);
    inner.push(<div key="c" style={{...abs, left: 64, top: 90, width: 122, height: 26, borderRadius: 6, background: C.paper}} />);
  } else if (kind === 1) {
    // 시계
    inner.push(<div key="r" style={{...abs, left: 150, top: 28, width: 86, height: 86, borderRadius: '50%', border: `9px solid ${C.ink}`, boxSizing: 'border-box'}} />);
    inner.push(<div key="b1" style={{...abs, left: 22, top: 44, width: 104, height: 18, borderRadius: 4, background: C.ink}} />);
    inner.push(<div key="b2" style={{...abs, left: 22, top: 74, width: 70, height: 14, borderRadius: 4, background: C.deep}} />);
  } else if (kind === 2) {
    // 막대 그래프
    [40, 58, 50, 76, 96].forEach((h, i) =>
      inner.push(<div key={i} style={{...abs, left: 60 + i * 28, top: 118 - h, width: 18, height: h, borderRadius: 4, background: i === 4 ? C.mint : C.card}} />)
    );
  } else if (kind === 3) {
    inner.push(<div key="r" style={{...abs, left: 85, top: 30, width: 80, height: 80, borderRadius: 22, background: C.ink}} />);
    inner.push(<div key="d" style={{...abs, left: 108, top: 53, width: 34, height: 34, borderRadius: '50%', background: C.mint}} />);
  } else if (kind === 4) {
    [0, 1, 2].forEach((i) =>
      inner.push(<div key={i} style={{...abs, left: 50 + i * 54, top: 48, width: 44, height: 44, borderRadius: '50%', background: i === 1 ? C.mint : C.paper}} />)
    );
  } else {
    inner.push(<div key="f" style={{...abs, left: 100, top: 24, width: 54, height: 70, borderRadius: 8, background: C.paper}} />);
    inner.push(
      <svg key="p" width={30} height={30} style={{...abs, left: 113, top: 44}}>
        <path d="M6 3 L27 15 L6 27 Z" fill={C.ink} />
      </svg>
    );
    inner.push(<div key="l" style={{...abs, left: 60, top: 108, width: 130, height: 6, borderRadius: 3, background: C.mint}} />);
  }
  return (
    <div style={{...abs, inset: 0, background: bg, borderRadius: 14, overflow: 'hidden'}}>
      {inner}
    </div>
  );
};

const TH = {x0: 140, y: 590, w: 250, h: 141, gap: 28};
const thumbX = (i) => TH.x0 + i * (TH.w + TH.gap);
const TRACK = {x0: 140, x1: 1780, y: 790};

// 떨어지는 판이 처음 바닥에 닿는 프레임
const firstLand = (d, fps) => {
  for (let f = d; f < d + 40; f++) {
    if (spring({frame: f - d, fps, config: {damping: 12, stiffness: 150, mass: 0.9, overshootClamping: true}}) >= 0.999) return f;
  }
  return d + 10;
};

const StackScene = ({frame, fps}) => {
  // 단계 B: 스택이 오른쪽 위로 작아진다
  const gB = lerp(frame, [T.phaseB, T.phaseB + 20], [0, 1], E_MOVE);
  const sc = interpolate(gB, [0, 1], [1, 0.6]);
  const dx = interpolate(gB, [0, 1], [0, 1780 - SL.w * 0.6 - SL.x]);
  const dy = interpolate(gB, [0, 1], [0, 150 - STACK_TOP]);
  const descOp = lerp(frame, [T.phaseB, T.phaseB + 6], [1, 0]);
  const allOut = lerp(frame, [T.expand - 6, T.expand + 4], [0, 1], E_IN);

  // 제목 두 줄
  const h1 = lerp(frame, [T.s2, T.s2 + 12], [0, 1]);
  const h2 = lerp(frame, [262, 276], [0, 1]);
  const hOut = lerp(frame, [334, 344], [0, 1], E_IN);

  // 계수기
  const idx = T.drops.reduce((a, d) => a + lerp(frame, [d + 7, d + 15], [0, 1], E_MOVE), 0);
  const cntOut = lerp(frame, [T.phaseB - 4, T.phaseB + 8], [0, 1], E_IN);

  // 시간선
  const trackP = lerp(frame, [268, 290], [0, 1], E_MOVE);
  const labelP = lerp(frame, [280, 292], [0, 1]);
  const playX = interpolate(frame, [306, 336], [TRACK.x0, TRACK.x1], {...CL, easing: Easing.inOut(Easing.quad)});
  const playS = sp(frame, 300, fps, {damping: 12});

  // 스택 맨 윗판(영상.html)의 단계 B 위치 중심
  const srcX = SL.x + dx + (SL.w * sc) / 2;
  const srcY = STACK_TOP + dy + (SL.h * sc) / 2;

  return (
    <AbsoluteFill>
      <Grid frame={frame} color="rgba(12,20,16,0.12)" />

      {/* 왼쪽 제목 */}
      <div style={{...txt, left: 140, top: 150, fontSize: 80, fontWeight: 800, color: C.ink, letterSpacing: '-0.02em'}}>
        <Rise inP={h1} outP={hOut}>파일이 쌓이면</Rise>
      </div>
      <div style={{...txt, left: 140, top: 254, fontSize: 80, fontWeight: 800, color: C.deep, letterSpacing: '-0.02em'}}>
        <Rise inP={h2} outP={hOut}>영상이 됩니다</Rise>
      </div>

      {/* 계수기 01~04 */}
      <div style={{...abs, left: 132, top: 330, height: 330, overflow: 'hidden', display: 'flex', alignItems: 'flex-end'}}>
        <div style={{transform: `translateY(${cntOut * 110}%)`, display: 'flex', alignItems: 'flex-end'}}>
          <div style={{height: 300, overflow: 'hidden'}}>
            <div style={{transform: `translateY(${-idx * 300}px)`}}>
              {['00', '01', '02', '03', '04'].map((n) => (
                <div key={n} style={{...txt, position: 'relative', fontSize: 300, height: 300, lineHeight: '300px', fontWeight: 900, color: C.ink, letterSpacing: '-0.04em'}}>
                  {n}
                </div>
              ))}
            </div>
          </div>
          <div style={{...txt, position: 'relative', fontSize: 92, fontWeight: 800, color: 'rgba(12,20,16,0.32)', marginLeft: 18, marginBottom: 34}}>/04</div>
        </div>
      </div>

      {/* 스택 */}
      <div
        style={{
          ...abs,
          inset: 0,
          transformOrigin: `${SL.x}px ${STACK_TOP}px`,
          transform: `translate(${dx}px, ${dy}px) scale(${sc})`,
          opacity: 1 - allOut,
        }}
      >
        {FILES.map((fl, k) => {
          const top = slabTop(k);
          const d = T.drops[k];
          const ph = lerp(frame, [T.s2 + k * 2, T.s2 + k * 2 + 8], [0, 1]);
          const landed = lerp(frame, [d + 4, d + 10], [1, 0]);
          const s = sp(frame, d, fps, {damping: 12, stiffness: 150, mass: 0.9, overshootClamping: true});
          const y = (1 - s) * -(top + SL.h + 80);
          const rot = (1 - s) * (k % 2 ? 5 : -5);
          // 위에 판이 떨어질 때 아래 판이 살짝 눌린다
          let nudge = 0;
          for (let j = k + 1; j < 4; j++) {
            const t0 = T.drops[j] + 6;
            nudge += 8 * Math.max(0, 1 - Math.abs(frame - t0) / 5) * (frame >= t0 ? 1 : 0);
          }
          const descP = lerp(frame, [d + 10, d + 22], [0, 1]);
          const hit = s >= 0.999 ? Math.max(0, 1 - (frame - firstLand(d, fps)) / 5) : 0;
          return (
            <React.Fragment key={k}>
              {/* 자리 표시(점선) */}
              <div
                style={{
                  ...abs,
                  left: SL.x,
                  top,
                  width: SL.w,
                  height: SL.h,
                  borderRadius: 28,
                  border: '3px dashed rgba(12,20,16,0.35)',
                  boxSizing: 'border-box',
                  opacity: ph * landed,
                }}
              />
              {frame >= d ? (
                <div
                  style={{
                    ...abs,
                    left: SL.x,
                    top,
                    width: SL.w,
                    height: SL.h,
                    borderRadius: 28,
                    background: fl.bg,
                    border: fl.border ? `4px solid ${fl.border}` : 'none',
                    boxSizing: 'border-box',
                    transform: `translateY(${y + nudge}px) rotate(${rot}deg) scale(${1 + 0.025 * hit}, ${1 - 0.1 * hit})`,
                    transformOrigin: 'bottom',
                    boxShadow: '0 18px 0 -6px rgba(12,20,16,0.12)',
                  }}
                >
                  <div style={{...txt, left: 48, top: 36, fontSize: 68, fontWeight: 800, color: fl.fg, letterSpacing: '-0.01em'}}>
                    {fl.name}
                  </div>
                  <div style={{...abs, left: 470, top: 28}}>
                    <SlabIcon kind={fl.icon} frame={frame} at={d + 6} fps={fps} />
                  </div>
                  <div style={{...txt, right: 48, top: 46, fontSize: 46, fontWeight: 600, color: fl.dc, opacity: descOp}}>
                    <Rise inP={descP}>{fl.desc}</Rise>
                  </div>
                </div>
              ) : null}
            </React.Fragment>
          );
        })}
      </div>

      {/* 시간선 */}
      <div style={{...abs, left: TRACK.x0, top: TRACK.y - 1, width: (TRACK.x1 - TRACK.x0) * trackP, height: 3, background: C.ink, opacity: 1 - allOut}} />
      {Array.from({length: 21}).map((_, t) => {
        const x = TRACK.x0 + (t / 20) * (TRACK.x1 - TRACK.x0);
        const major = t % 5 === 0;
        const p = lerp(frame, [270 + t * 0.8, 280 + t * 0.8], [0, 1]);
        return (
          <div
            key={t}
            style={{
              ...abs,
              left: x - 1.5,
              top: TRACK.y,
              width: 3,
              height: major ? 26 : 12,
              background: C.ink,
              opacity: (major ? 1 : 0.5) * (1 - allOut),
              transform: `scaleY(${p})`,
              transformOrigin: 'top',
            }}
          />
        );
      })}
      {[0, 5, 10, 15, 20].map((t) => {
        const x = TRACK.x0 + (t / 20) * (TRACK.x1 - TRACK.x0);
        return (
          <div key={t} style={{...txt, left: x - 100, width: 200, textAlign: t === 0 ? 'left' : t === 20 ? 'right' : 'center', marginLeft: t === 0 ? 100 : t === 20 ? -100 : 0, top: TRACK.y + 40, fontSize: 40, fontWeight: 700, color: 'rgba(12,20,16,0.72)', opacity: 1 - allOut}}>
            <Rise inP={labelP} outP={hOut}>{t}초</Rise>
          </div>
        );
      })}

      {/* 스택에서 흘러나와 시간선에 놓이는 장면들 */}
      {[0, 1, 2, 3, 4, 5].map((i) => {
        const at = 278 + i * 5;
        if (frame < at) return null;
        const s = sp(frame, at, fps, {damping: 15, stiffness: 120});
        const tx = thumbX(i) + TH.w / 2;
        const ty = TH.y + TH.h / 2;
        const x = interpolate(s, [0, 1], [srcX, tx]);
        // 먼저 아래로 떨어지고(세로 빠름) 시간선을 따라 옆으로 미끄러진다
        const sy = Math.min(1.02, s * 1.7);
        const y = interpolate(sy, [0, 1], [srcY, ty]);
        const scale = interpolate(s, [0, 1], [0.25, 1]);
        const rot = (1 - s) * (i % 2 ? 14 : -14);
        const passX = thumbX(i);
        const lit = frame >= 306 ? lerp(frame, [306 + ((passX - TRACK.x0) / (TRACK.x1 - TRACK.x0)) * 30, 312 + ((passX - TRACK.x0) / (TRACK.x1 - TRACK.x0)) * 30], [0, 1]) : 0;
        return (
          <div
            key={i}
            style={{
              ...abs,
              left: x - TH.w / 2,
              top: y - TH.h / 2 - lit * 14,
              width: TH.w,
              height: TH.h,
              transform: `scale(${scale}) rotate(${rot}deg)`,
              opacity: i === 0 ? 1 : 1 - allOut,
            }}
          >
            <Thumb kind={i} />
            <div style={{...abs, inset: -7, borderRadius: 20, border: `5px solid ${C.ink}`, opacity: lit}} />
          </div>
        );
      })}

      {/* 재생 막대 */}
      <div style={{...abs, left: playX - 2, top: 560, width: 4, height: TRACK.y - 560 + 30, background: C.ink, transform: `scaleY(${playS})`, transformOrigin: 'bottom', opacity: 1 - allOut}} />
      <div style={{...abs, left: playX - 20, top: 540, width: 40, height: 40, borderRadius: '50%', background: C.mint, border: `5px solid ${C.ink}`, boxSizing: 'border-box', transform: `scale(${playS})`, opacity: 1 - allOut}} />
    </AbsoluteFill>
  );
};

// 첫 칸이 화면 전체로 커지며 예시 장면으로
const Expand = ({frame}) => {
  const t = lerp(frame, [T.expand, T.s3 - 2], [0, 1], E_MOVE);
  const x = interpolate(t, [0, 1], [TH.x0, 0]);
  const y = interpolate(t, [0, 1], [TH.y - 14, 0]);
  const w = interpolate(t, [0, 1], [TH.w, W]);
  const h = interpolate(t, [0, 1], [TH.h, H]);
  return (
    <div style={{...abs, left: x, top: y, width: w, height: h, borderRadius: 14 * (1 - t), background: C.black, overflow: 'hidden'}} />
  );
};

// ─── S3: 예시 장면 3컷 (가상 주제: 동네 플리마켓) ─────────────
const ExampleHud = ({frame, dark, n}) => {
  const col = dark ? 'rgba(241,243,240,0.78)' : 'rgba(12,20,16,0.72)';
  const p = lerp(frame, [T.s3, T.s3 + 10], [0, 1]);
  return (
    <>
      <div style={{...txt, left: 120, top: 64, fontSize: 40, fontWeight: 700, color: col}}>
        <Rise inP={p}>예시 · 동네 플리마켓 안내</Rise>
      </div>
      <div style={{...txt, right: 120, top: 64, fontSize: 40, fontWeight: 700, color: col}}>장면 {n} / 3</div>
    </>
  );
};

const Cut1 = ({frame, fps}) => {
  const punch = lerp(frame, [T.s3, T.s3 + 10], [1.06, 1]);
  const roof = lerp(frame, [T.s3 + 2, T.s3 + 12], [0, 1], E_MOVE);
  const posts = lerp(frame, [T.s3 + 6, T.s3 + 16], [0, 1], E_MOVE);
  return (
    <AbsoluteFill style={{transform: `scale(${punch})`}}>
      <Grid frame={frame} color="rgba(241,243,240,0.16)" />
      <Wipe frame={frame} at={T.s3 + 1} dur={10} style={{left: 120, top: 300, fontSize: 120, fontWeight: 700, color: C.sub}}>
        우리 동네
      </Wipe>
      <Wipe frame={frame} at={T.s3 + 4} dur={12} style={{left: 110, top: 450, fontSize: 236, fontWeight: 900, color: C.paper, letterSpacing: '-0.03em'}}>
        플리마켓
      </Wipe>
      {/* 노점 그림: 막대 · 둥근 사각형 · 원 */}
      <div style={{...abs, left: 1190, top: 300, width: 540, height: 30, borderRadius: 15, background: C.card, transform: `scaleX(${roof})`}} />
      {[0, 1, 2, 3, 4].map((i) => {
        const s = sp(frame, T.s3 + 4 + i * 2, fps, {damping: 11, stiffness: 190});
        return (
          <div
            key={i}
            style={{
              ...abs,
              left: 1215 + i * 98,
              top: 330,
              width: 98,
              height: 160,
              borderRadius: '0 0 49px 49px',
              background: i % 2 ? C.paper : C.mint,
              transform: `translateY(${(1 - s) * -240}px)`,
              opacity: s > 0.02 ? 1 : 0,
            }}
          />
        );
      })}
      {[1236, 1684].map((x) => (
        <div key={x} style={{...abs, left: x - 14, top: 490, width: 28, height: 330, borderRadius: 14, background: C.card, transform: `scaleY(${posts})`, transformOrigin: 'top'}} />
      ))}
      <div
        style={{
          ...abs,
          left: 1180,
          top: 700,
          width: 560,
          height: 130,
          borderRadius: 24,
          background: C.paper,
          transform: `scale(${sp(frame, T.s3 + 10, fps, {damping: 12, stiffness: 180})})`,
        }}
      />
      {[
        {x: 1270, c: C.mint, r: '50%', b: null},
        {x: 1410, c: C.card, r: 22, b: null},
        {x: 1550, c: 'transparent', r: '50%', b: C.mint},
      ].map((g, i) => {
        const s = sp(frame, T.s3 + 14 + i * 3, fps, {damping: 9, stiffness: 200});
        return (
          <div
            key={i}
            style={{
              ...abs,
              left: g.x,
              top: 596,
              width: 100,
              height: 100,
              borderRadius: g.r,
              background: g.c,
              border: g.b ? `22px solid ${g.b}` : 'none',
              boxSizing: 'border-box',
              transform: `translateY(${(1 - s) * -120}px) scale(${Math.max(0, s)})`,
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};

const Cut2 = ({frame, fps}) => {
  const a = T.cut2;
  const punch = lerp(frame, [a, a + 10], [1.06, 1]);
  const ringS = sp(frame, a, fps, {damping: 12, stiffness: 170});
  const hands = sp(frame, a + 4, fps, {damping: 13, stiffness: 90});
  const hourRot = interpolate(hands, [0, 1], [-240, -60]);
  const minRot = interpolate(hands, [0, 1], [-720, 0]);
  const cx = 1530;
  const cy = 560;
  return (
    <AbsoluteFill style={{transform: `scale(${punch})`}}>
      <Grid frame={frame} color="rgba(12,20,16,0.12)" />
      <div style={{...txt, left: 116, top: 300, fontSize: 212, fontWeight: 900, color: C.ink, letterSpacing: '-0.03em'}}>
        <Rise inP={lerp(frame, [a + 1, a + 12], [0, 1])}>토요일</Rise>
        <span style={{display: 'inline-block', width: 48}} />
        <Rise inP={lerp(frame, [a + 4, a + 15], [0, 1])}>10시</Rise>
      </div>
      <Wipe frame={frame} at={a + 6} dur={12} bar={C.deep} style={{left: 124, top: 590, fontSize: 132, fontWeight: 800, color: C.deep}}>
        중앙공원
      </Wipe>
      {/* 시계: 원 · 막대 */}
      <div
        style={{
          ...abs,
          left: cx - 230,
          top: cy - 230,
          width: 460,
          height: 460,
          borderRadius: '50%',
          border: `34px solid ${C.ink}`,
          boxSizing: 'border-box',
          transform: `scale(${ringS})`,
        }}
      />
      {Array.from({length: 12}).map((_, i) => {
        const p = lerp(frame, [a + 6 + i * 0.6, a + 12 + i * 0.6], [0, 1]);
        return (
          <div
            key={i}
            style={{
              ...abs,
              left: cx - 6,
              top: cy - 6,
              width: 12,
              height: 12,
              transform: `rotate(${i * 30}deg) translateY(-160px) scaleY(${p * (i % 3 === 0 ? 3.2 : 1.8)})`,
              background: i % 3 === 0 ? C.ink : 'rgba(12,20,16,0.55)',
              borderRadius: 6,
            }}
          />
        );
      })}
      <div style={{...abs, left: cx - 12, top: cy - 120, width: 24, height: 132, borderRadius: 12, background: C.ink, transformOrigin: '12px 120px', transform: `rotate(${hourRot}deg) scaleY(${Math.min(1, ringS)})`}} />
      <div style={{...abs, left: cx - 8, top: cy - 172, width: 16, height: 184, borderRadius: 8, background: C.deep, transformOrigin: '8px 172px', transform: `rotate(${minRot}deg) scaleY(${Math.min(1, ringS)})`}} />
      <div style={{...abs, left: cx - 26, top: cy - 26, width: 52, height: 52, borderRadius: '50%', background: C.mint, border: `8px solid ${C.ink}`, boxSizing: 'border-box', transform: `scale(${ringS})`}} />
    </AbsoluteFill>
  );
};

const Cut3 = ({frame, fps}) => {
  const a = T.cut3;
  const punch = lerp(frame, [a, a + 10], [1.06, 1]);
  const n = Math.round(lerp(frame, [a + 2, a + 30], [0, 48], Easing.out(Easing.cubic)));
  const heights = [180, 250, 210, 330, 290, 450];
  const base = 830;
  return (
    <AbsoluteFill style={{transform: `scale(${punch})`}}>
      <Grid frame={frame} color="rgba(241,243,240,0.15)" />
      <div style={{...txt, left: 120, top: 250, fontSize: 100, fontWeight: 800, color: C.paper}}>
        <Rise inP={lerp(frame, [a + 1, a + 12], [0, 1])}>판매자</Rise>
      </div>
      <div style={{...abs, left: 104, top: 380, display: 'flex', alignItems: 'flex-end'}}>
        <Rise inP={lerp(frame, [a + 1, a + 12], [0, 1])}>
          <span style={{...txt, position: 'relative', display: 'inline-block', width: 400, textAlign: 'right', fontSize: 360, fontWeight: 900, color: C.mint, letterSpacing: '-0.04em'}}>
            {n}
          </span>
        </Rise>
        <Rise inP={lerp(frame, [a + 5, a + 16], [0, 1])} style={{marginLeft: 20, marginBottom: 30}}>
          <span style={{...txt, position: 'relative', fontSize: 150, fontWeight: 800, color: C.paper}}>팀</span>
        </Rise>
      </div>
      <div style={{...abs, left: 1060, top: base, width: 760 * lerp(frame, [a, a + 12], [0, 1], E_MOVE), height: 4, background: 'rgba(241,243,240,0.6)'}} />
      {heights.map((h, i) => {
        const s = sp(frame, a + 4 + i * 3, fps, {damping: 13, stiffness: 150});
        const dot = sp(frame, a + 16 + i * 3, fps, {damping: 9, stiffness: 220});
        return (
          <React.Fragment key={i}>
            <div style={{...abs, left: 1090 + i * 120, top: base - h, width: 80, height: h, borderRadius: '20px 20px 0 0', background: i === 5 ? C.mint : C.card, transform: `scaleY(${s})`, transformOrigin: 'bottom'}} />
            <div style={{...abs, left: 1090 + i * 120 + 18, top: base - h * s - 64, width: 44, height: 44, borderRadius: '50%', background: i === 5 ? C.mint : 'transparent', border: i === 5 ? 'none' : `8px solid ${C.card}`, boxSizing: 'border-box', transform: `scale(${Math.max(0, dot)})`}} />
          </React.Fragment>
        );
      })}
    </AbsoluteFill>
  );
};

// ─── 비트: 종이 위 파일 실루엣 (글 없음) ──────────────────────
const FILE_PATH = 'M36 0 H206 L300 94 V344 A36 36 0 0 1 264 380 H36 A36 36 0 0 1 0 344 V36 A36 36 0 0 1 36 0 Z';
const FOLD_PATH = 'M206 0 V62 A32 32 0 0 0 238 94 H300 Z';

const BeatFile = ({frame, fps}) => {
  const s = sp(frame, T.beat3, fps, {damping: 14, stiffness: 160});
  const scale = interpolate(s, [0, 1], [2.6, 1]);
  const rot = interpolate(s, [0, 1], [14, 0]);
  return (
    <AbsoluteFill>
      <Grid frame={frame} color="rgba(12,20,16,0.12)" />
      <svg width={300} height={380} style={{...abs, left: W / 2 - 150, top: 450 - 190, transform: `scale(${scale}) rotate(${rot}deg)`}}>
        <path d={FILE_PATH} fill={C.ink} />
        <path d={FOLD_PATH} fill={C.mint} />
      </svg>
    </AbsoluteFill>
  );
};

// ─── S4: 영상.mp4 → MOTION GRAPHICS ──────────────────────────
const Ending = ({frame, fps}) => {
  const a = T.s4;
  const move = lerp(frame, [a + 24, a + 42], [0, 1], E_MOVE);
  const iconX = interpolate(move, [0, 1], [W / 2, 380]);
  const iconS = interpolate(move, [0, 1], [1, 0.82]);
  const stripeColors = [C.ink, C.deep, C.sage, C.mint];
  const collapse = lerp(frame, [a + 12, a + 18], [0, 1], E_IN);
  const play = sp(frame, a + 15, fps, {damping: 10, stiffness: 200});
  const labelP = lerp(frame, [a + 6, a + 18], [0, 1]);
  const lineP = lerp(frame, [a + 36, a + 56], [0, 1], E_MOVE);
  const dotT = lerp(frame, [a + 40, a + 72], [0, 1], E_MOVE);
  return (
    <AbsoluteFill>
      <Grid frame={frame} color="rgba(241,243,240,0.16)" />
      {/* 파일 아이콘 */}
      <div style={{...abs, left: iconX - 150, top: 230, width: 300, height: 520, transform: `scale(${iconS})`, transformOrigin: '150px 220px'}}>
        <svg width={300} height={380} style={{...abs, left: 0, top: 30}}>
          <path d={FILE_PATH} fill={C.paper} />
          <path d={FOLD_PATH} fill={C.sage} />
        </svg>
        {stripeColors.map((c, i) => {
          const p = lerp(frame, [a + i * 2, a + 8 + i * 2], [0, 1], E_MOVE);
          return (
            <div
              key={i}
              style={{
                ...abs,
                left: 50,
                top: 160 + i * 46,
                width: 200,
                height: 28,
                borderRadius: 14,
                background: c,
                clipPath: `inset(0 ${(1 - p) * 100}% 0 0)`,
                transform: `scale(${1 - collapse}, ${1 - collapse})`,
                transformOrigin: 'center',
              }}
            />
          );
        })}
        <div style={{...abs, left: 80, top: 160, width: 140, height: 140, borderRadius: '50%', background: C.ink, transform: `scale(${Math.max(0, play)})`}}>
          <svg width={140} height={140} style={{...abs, left: 0, top: 0}}>
            <path d="M56 40 L102 70 L56 100 Z" fill={C.mint} stroke={C.mint} strokeWidth={8} strokeLinejoin="round" />
          </svg>
        </div>
        <div style={{...txt, left: -100, width: 500, top: 440, textAlign: 'center', fontSize: 72, fontWeight: 800, color: C.paper}}>
          <Rise inP={labelP}>영상.mp4</Rise>
        </div>
      </div>

      {/* 제목 */}
      <Wipe frame={frame} at={a + 30} dur={12} style={{left: 660, top: 246, fontSize: 184, fontWeight: 900, color: C.paper, letterSpacing: '-0.01em'}}>
        MOTION
      </Wipe>
      <Wipe frame={frame} at={a + 33} dur={12} style={{left: 660, top: 436, fontSize: 184, fontWeight: 900, color: C.paper, letterSpacing: '-0.01em'}}>
        GRAPHICS
      </Wipe>
      <div style={{...txt, left: 666, top: 676, fontSize: 52, fontWeight: 600, color: C.sub}}>
        <Rise inP={lerp(frame, [a + 34, a + 46], [0, 1])}>내 주제의 짧은 소개 영상을 처음부터 만듭니다.</Rise>
      </div>
      {/* 시간선 메아리 */}
      <div style={{...abs, left: 664, top: 860, width: 1116 * lineP, height: 3, background: 'rgba(241,243,240,0.35)'}} />
      <div style={{...abs, left: 664 + 1116 * dotT - 16, top: 845, width: 32, height: 32, borderRadius: '50%', background: C.mint, transform: `scale(${lineP})`}} />
      <div style={{...abs, left: 1780 - 13, top: 848, width: 26, height: 26, background: C.paper, transform: `rotate(45deg) scale(${lineP})`}} />
    </AbsoluteFill>
  );
};

// ─── 전체 ──────────────────────────────────────────────────
export const TodayVideo = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const bg = bgAt(frame);
  const hudDark = frame < T.s2 - 6;
  const hudCol = hudDark ? 'rgba(241,243,240,0.7)' : 'rgba(12,20,16,0.62)';
  const showHud = frame >= T.beat2 && frame < T.expand + 4;
  const hudIn = lerp(frame, [T.beat2 + 4, T.beat2 + 16], [0, 1]);

  let scene = null;
  if (frame < T.beat1) scene = <BeatRing frame={frame} fps={fps} />;
  else if (frame < T.beat2) scene = <BeatShapes frame={frame} fps={fps} />;
  else if (frame < T.s2) scene = <TitleScene frame={frame} fps={fps} />;
  else if (frame < T.s3) scene = <StackScene frame={frame} fps={fps} />;
  else if (frame < T.cut2) scene = <Cut1 frame={frame} fps={fps} />;
  else if (frame < T.cut3) scene = <Cut2 frame={frame} fps={fps} />;
  else if (frame < T.beat3) scene = <Cut3 frame={frame} fps={fps} />;
  else if (frame < T.s4) scene = <BeatFile frame={frame} fps={fps} />;
  else scene = <Ending frame={frame} fps={fps} />;

  const exNo = frame < T.cut2 ? 1 : frame < T.cut3 ? 2 : 3;
  const exDark = exNo !== 2;

  return (
    <AbsoluteFill style={{background: bg, overflow: 'hidden'}}>
      {scene}
      {frame >= T.barWipe && frame < T.s2 ? <BarWipe frame={frame} /> : null}
      {frame >= T.expand && frame < T.s3 ? <Expand frame={frame} /> : null}
      {showHud ? (
        <>
          <div style={{...txt, left: 96, top: 60, fontSize: 40, fontWeight: 700, color: hudCol}}>
            <Rise inP={hudIn}>모션그래픽 · 1주차</Rise>
          </div>
          <Timecode frame={frame} color={hudCol} />
        </>
      ) : null}
      {frame >= T.s3 && frame < T.beat3 ? <ExampleHud frame={frame} dark={exDark} n={exNo} /> : null}
    </AbsoluteFill>
  );
};
