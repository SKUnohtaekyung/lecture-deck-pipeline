import React from 'react';
import {
  AbsoluteFill,
  Easing,
  interpolate,
  interpolateColors,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import {loadFont} from '@remotion/fonts';

// 덱 색 (kit 디자인 시안과 같은 값)
const C = {
  ink: '#0C1410',
  black: '#0A0D0B',
  paper: '#F6F7F5',
  card: '#E7ECE8',
  mint: '#43E39A',
  deep: '#0F3B2C',
  onDark: '#EEF5F1',
  onDark2: '#B4C6BC',
};

const FONT = 'PretendardMG';
loadFont({
  family: FONT,
  url: staticFile('PretendardVariable.woff2'),
  weight: '100 900',
  format: 'woff2',
});

export const FPS = 30;
export const DURATION = 285; // 9.5초

// 장면 경계(프레임)
const T = {
  dotIn: 8,
  keyA: 26, // 키프레임 1
  keyB: 58, // 키프레임 2
  wipe1: 62, // 검정 → 종이
  s2: 78,
  s3: 138,
  wipe2: 206, // 종이 → 검정
  end: 285,
};

const CL = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'};
const EASE_MOVE = Easing.bezier(0.6, 0, 0.2, 1);
const EASE_WIPE = Easing.bezier(0.7, 0, 0.3, 1);
const EASE_OUT = Easing.bezier(0.16, 0.84, 0.24, 1);

const W = 1920;
const H = 1080;

const base = {
  position: 'absolute',
  fontFamily: `${FONT}, sans-serif`,
  fontFeatureSettings: '"tnum"',
};

// ─── 공통: 격자선 ───────────────────────────────────────────
const Grid = ({color, frame, start = -100, cell = 120}) => {
  const cols = Math.floor(W / cell);
  const rows = Math.floor(H / cell);
  const lines = [];
  for (let i = 1; i < cols; i++) {
    const p = interpolate(frame, [start + i * 0.6, start + i * 0.6 + 14], [0, 1], {
      ...CL,
      easing: EASE_OUT,
    });
    lines.push(
      <div
        key={`v${i}`}
        style={{
          position: 'absolute',
          left: i * cell,
          top: 0,
          width: 2,
          height: H,
          background: color,
          transform: `scaleY(${p})`,
          transformOrigin: 'top',
        }}
      />
    );
  }
  for (let j = 1; j < rows; j++) {
    const p = interpolate(frame, [start + j * 0.8, start + j * 0.8 + 14], [0, 1], {
      ...CL,
      easing: EASE_OUT,
    });
    lines.push(
      <div
        key={`h${j}`}
        style={{
          position: 'absolute',
          left: 0,
          top: j * cell,
          width: W,
          height: 2,
          background: color,
          transform: `scaleX(${p})`,
          transformOrigin: 'left',
        }}
      />
    );
  }
  return <AbsoluteFill>{lines}</AbsoluteFill>;
};

// 마스크 안에서 아래→위로 올라오는 글자
const Rise = ({frame, at, children, style, dur = 16}) => {
  const p = interpolate(frame, [at, at + dur], [0, 1], {...CL, easing: EASE_OUT});
  return (
    <span
      style={{
        display: 'inline-block',
        overflow: 'hidden',
        verticalAlign: 'top',
        paddingBottom: '0.08em',
        ...style,
      }}
    >
      <span style={{display: 'inline-block', transform: `translateY(${(1 - p) * 110}%)`}}>
        {children}
      </span>
    </span>
  );
};

const Caption = ({frame, inAt, outAt, color, children}) => {
  const pin = interpolate(frame, [inAt, inAt + 14], [0, 1], {...CL, easing: EASE_OUT});
  const pout = interpolate(frame, [outAt - 8, outAt], [1, 0], CL);
  return (
    <div
      style={{
        ...base,
        left: 120,
        top: 96,
        fontSize: 52,
        fontWeight: 650,
        letterSpacing: '-0.02em',
        color,
        opacity: Math.min(pin, pout),
        transform: `translateY(${(1 - pin) * 24}px)`,
      }}
    >
      {children}
    </div>
  );
};

const Timecode = ({frame, color}) => {
  const s = Math.floor(frame / FPS);
  const f = frame % FPS;
  const pad = (n) => String(n).padStart(2, '0');
  return (
    <div
      style={{
        ...base,
        right: 120,
        top: 104,
        fontSize: 40,
        fontWeight: 600,
        color,
        letterSpacing: '0.02em',
      }}
    >
      00:{pad(s)}:{pad(f)}
    </div>
  );
};

const Diamond = ({x, y, size, color, scale = 1}) => (
  <div
    style={{
      position: 'absolute',
      left: x - size / 2,
      top: y - size / 2,
      width: size,
      height: size,
      background: color,
      borderRadius: 4,
      transform: `rotate(45deg) scale(${scale})`,
    }}
  />
);

// ─── 장면 1: 점 하나 + 시간 막대 ─────────────────────────────
const TL = {x0: 240, x1: 1680, y: 880, span: 72}; // 시간 막대: 0~72프레임
const fx = (f) => TL.x0 + (f / TL.span) * (TL.x1 - TL.x0);
const DOT = {x0: 360, x1: 1560, y: 470, r: 44};
const dotX = (frame) =>
  interpolate(frame, [T.keyA, T.keyB], [DOT.x0, DOT.x1], {...CL, easing: EASE_MOVE});

const Scene1 = ({frame, fps}) => {
  const dotS = spring({frame: frame - T.dotIn, fps, config: {damping: 11, stiffness: 160}});
  const x = dotX(frame);
  const track = interpolate(frame, [2, 22], [0, 1], {...CL, easing: EASE_OUT});
  const ghostsOut = interpolate(frame, [T.keyB + 2, T.wipe1 + 8], [1, 0], CL);
  const ghosts = [];
  for (let g = T.keyA; g <= T.keyB; g += 2) {
    if (frame < g) continue;
    ghosts.push(
      <div
        key={g}
        style={{
          position: 'absolute',
          left: dotX(g) - DOT.r,
          top: DOT.y - DOT.r,
          width: DOT.r * 2,
          height: DOT.r * 2,
          borderRadius: '50%',
          border: `3px solid rgba(238,245,241,${0.34 * ghostsOut})`,
          boxSizing: 'border-box',
        }}
      />
    );
  }
  const playX = fx(Math.min(frame, TL.span));
  const kA = spring({frame: frame - 14, fps, config: {damping: 12}});
  const kB = spring({frame: frame - 19, fps, config: {damping: 12}});
  const pulse = (k) => 1 + 0.35 * Math.max(0, 1 - Math.abs(frame - k) / 5);
  const ticks = [];
  for (let t = 0; t <= TL.span; t += 6) {
    const major = t % 30 === 0;
    ticks.push(
      <div
        key={t}
        style={{
          position: 'absolute',
          left: fx(t) - 1,
          top: TL.y + 18,
          width: 2,
          height: major ? 26 : 14,
          background: `rgba(238,245,241,${major ? 0.5 : 0.25})`,
          opacity: track,
        }}
      />
    );
  }
  return (
    <AbsoluteFill style={{background: C.black}}>
      <Grid color="rgba(238,245,241,0.07)" frame={frame} start={-30} />
      {/* 점이 지나가는 길 */}
      <div
        style={{
          position: 'absolute',
          left: DOT.x0,
          top: DOT.y - 1,
          width: DOT.x1 - DOT.x0,
          height: 2,
          background: 'rgba(238,245,241,0.22)',
          transform: `scaleX(${interpolate(frame, [4, 24], [0, 1], {...CL, easing: EASE_OUT})})`,
          transformOrigin: 'left',
        }}
      />
      {ghosts}
      {/* 민트 점 */}
      <div
        style={{
          position: 'absolute',
          left: x - DOT.r,
          top: DOT.y - DOT.r,
          width: DOT.r * 2,
          height: DOT.r * 2,
          borderRadius: '50%',
          background: C.mint,
          transform: `scale(${dotS})`,
        }}
      />
      {/* 시간 막대 */}
      <div
        style={{
          position: 'absolute',
          left: TL.x0,
          top: TL.y - 3,
          width: TL.x1 - TL.x0,
          height: 6,
          borderRadius: 3,
          background: 'rgba(238,245,241,0.28)',
          transform: `scaleX(${track})`,
          transformOrigin: 'left',
        }}
      />
      {ticks}
      {/* 두 키프레임 사이 구간 */}
      <div
        style={{
          position: 'absolute',
          left: fx(T.keyA),
          top: TL.y - 3,
          width: Math.max(0, Math.min(playX, fx(T.keyB)) - fx(T.keyA)),
          height: 6,
          background: C.onDark,
        }}
      />
      <Diamond x={fx(T.keyA)} y={TL.y} size={34} color={C.onDark} scale={kA * pulse(T.keyA)} />
      <Diamond x={fx(T.keyB)} y={TL.y} size={34} color={C.onDark} scale={kB * pulse(T.keyB)} />
      {/* 재생 헤드 */}
      <div
        style={{
          position: 'absolute',
          left: playX - 2,
          top: TL.y - 60,
          width: 4,
          height: 96,
          background: C.onDark,
          opacity: track,
        }}
      />
      <div
        style={{
          position: 'absolute',
          left: playX - 14,
          top: TL.y - 76,
          width: 28,
          height: 20,
          borderRadius: 6,
          background: C.onDark,
          opacity: track,
        }}
      />
      <Caption frame={frame} inAt={-20} outAt={T.wipe1 + 6} color={C.onDark}>
        점 하나가 시간을 따라 움직입니다.
      </Caption>
    </AbsoluteFill>
  );
};

// ─── 장면 2: 도형이 모여 장면 카드가 됨 ───────────────────────
const CARD = {x: 480, y: 250, w: 960, h: 580, r: 44};
// 각 도형: 흩어진 자리(s) → 카드 안 자리(e). 좌표는 화면 기준 왼쪽 위.
const SHAPES = [
  {id: 'circle', w: 180, h: 180, r: 90, s: [250, 640], e: [CARD.x + 110, CARD.y + 100], rot: 0, from: C.mint, to: C.mint},
  {id: 'square', w: 180, h: 180, r: 40, s: [1560, 300], e: [CARD.x + 340, CARD.y + 100], rot: 18, from: C.ink, to: C.card},
  {id: 'v1', w: 48, h: 110, r: 14, s: [1500, 720], e: [CARD.x + 620, CARD.y + 170], rot: -12, from: C.ink, to: C.onDark2, grow: 0.5},
  {id: 'v2', w: 48, h: 170, r: 14, s: [1600, 690], e: [CARD.x + 700, CARD.y + 110], rot: 10, from: C.ink, to: C.onDark2, grow: 0.8},
  {id: 'v3', w: 48, h: 230, r: 14, s: [1700, 660], e: [CARD.x + 780, CARD.y + 50], rot: -6, from: C.ink, to: C.onDark, grow: 1},
  {id: 'b1', w: 560, h: 40, r: 20, s: [200, 330], e: [CARD.x + 110, CARD.y + 380], rot: -8, from: C.ink, to: C.onDark},
  {id: 'b2', w: 360, h: 40, r: 20, s: [560, 880], e: [CARD.x + 110, CARD.y + 450], rot: 6, from: C.ink, to: C.onDark2},
];

const Scene2 = ({frame, fps}) => {
  const exit = interpolate(frame, [T.s3 - 4, T.s3 + 8], [0, 1], {...CL, easing: EASE_WIPE});
  const cardS = spring({frame: frame - 100, fps, config: {damping: 16, stiffness: 140}});
  return (
    <AbsoluteFill style={{background: C.paper}}>
      <Grid color="rgba(12,20,16,0.08)" frame={frame} start={-100} />
      <AbsoluteFill
        style={{
          opacity: 1 - exit,
          transform: `translateY(${-exit * 80}px) scale(${1 - exit * 0.06})`,
        }}
      >
        {/* 장면 카드 */}
        <div
          style={{
            position: 'absolute',
            left: CARD.x,
            top: CARD.y,
            width: CARD.w,
            height: CARD.h,
            borderRadius: CARD.r,
            background: C.ink,
            opacity: interpolate(cardS, [0, 0.3], [0, 1], CL),
            transform: `scale(${0.82 + 0.18 * cardS})`,
          }}
        />
        {SHAPES.map((sh, i) => {
          const pop = spring({frame: frame - (T.s2 + 4 + i * 2), fps, config: {damping: 12, stiffness: 180}});
          const fly = spring({frame: frame - (96 + i * 2.5), fps, config: {damping: 17, stiffness: 120}});
          const x = interpolate(fly, [0, 1], [sh.s[0], sh.e[0]]);
          const y = interpolate(fly, [0, 1], [sh.s[1], sh.e[1]]);
          const rot = interpolate(fly, [0, 1], [sh.rot, 0]);
          const col = interpolateColors(Math.min(1, Math.max(0, fly)), [0, 1], [sh.from, sh.to]);
          // 카드 안에서 막대가 자라는 움직임(그림 안의 시간)
          let hh = sh.h;
          let yy = y;
          if (sh.grow) {
            const g = interpolate(frame, [118 + i, 132 + i], [0, 1], {...CL, easing: EASE_OUT});
            const k = interpolate(g, [0, 0.5, 1], [1, 0.35 + 0.3 * sh.grow, 1]);
            hh = sh.h * k;
            yy = y + (sh.h - hh);
          }
          let ww = sh.w;
          if (sh.id === 'b1' || sh.id === 'b2') {
            const g = interpolate(frame, [120, 136], [0, 1], {...CL, easing: EASE_OUT});
            ww = sh.w * interpolate(g, [0, 0.5, 1], [1, 0.6, 1]);
          }
          return (
            <div
              key={sh.id}
              style={{
                position: 'absolute',
                left: x,
                top: yy,
                width: ww,
                height: hh,
                borderRadius: sh.r,
                background: col,
                transform: `rotate(${rot}deg) scale(${pop})`,
              }}
            />
          );
        })}
      </AbsoluteFill>
      <Caption frame={frame} inAt={T.s2 + 4} outAt={T.s3 + 2} color={C.ink}>
        도형이 모여 장면이 됩니다.
      </Caption>
    </AbsoluteFill>
  );
};

// ─── 장면 3: 그림 + 시간 = 모션그래픽 ─────────────────────────
const Scene3 = ({frame}) => {
  const big = {
    ...base,
    left: 0,
    width: W,
    textAlign: 'center',
    fontSize: 200,
    fontWeight: 800,
    letterSpacing: '-0.035em',
    lineHeight: 1.1,
    color: C.ink,
    whiteSpace: 'nowrap',
  };
  const under = interpolate(frame, [170, 186], [0, 1], {...CL, easing: EASE_OUT});
  return (
    <AbsoluteFill style={{background: C.paper}}>
      <Grid color="rgba(12,20,16,0.08)" frame={frame} start={-100} />
      <div style={{...big, top: 250}}>
        <Rise frame={frame} at={T.s3 + 4}>그림</Rise>
        <Rise frame={frame} at={T.s3 + 9} style={{color: C.deep, margin: '0 0.22em'}}>
          +
        </Rise>
        <Rise frame={frame} at={T.s3 + 13}>시간</Rise>
      </div>
      <div style={{...big, top: 520}}>
        <Rise frame={frame} at={158} style={{marginRight: '0.22em'}}>
          =
        </Rise>
        <Rise frame={frame} at={161} style={{color: C.deep}}>
          모션그래픽
        </Rise>
      </div>
      {/* 민트 밑줄(이 장면의 강조 한 곳 · 글자색이 아니라 도형) */}
      <div
        style={{
          position: 'absolute',
          left: 640,
          top: 790,
          width: 816,
          height: 22,
          borderRadius: 11,
          background: C.mint,
          transform: `scaleX(${under})`,
          transformOrigin: 'left',
        }}
      />
    </AbsoluteFill>
  );
};

// ─── 장면 4: 마지막 정지 ──────────────────────────────────────
const MiniCard = ({x, y, rot, op, tone, dim = 1}) => (
  <div
    style={{
      position: 'absolute',
      left: x,
      top: y,
      width: 400,
      height: 250,
      borderRadius: 26,
      background: tone,
      border: '2px solid rgba(238,245,241,0.18)',
      transform: `rotate(${rot}deg)`,
      opacity: op,
      overflow: 'hidden',
    }}
  >
    <div style={{position: 'absolute', inset: 0, opacity: dim}}>
    <div style={{position: 'absolute', left: 40, top: 40, width: 76, height: 76, borderRadius: 38, background: C.card}} />
    <div style={{position: 'absolute', left: 140, top: 40, width: 76, height: 76, borderRadius: 18, background: 'rgba(231,236,232,0.45)'}} />
    <div style={{position: 'absolute', left: 40, top: 150, width: 240, height: 18, borderRadius: 9, background: C.onDark}} />
    <div style={{position: 'absolute', left: 40, top: 186, width: 150, height: 18, borderRadius: 9, background: 'rgba(238,245,241,0.45)'}} />
    <div style={{position: 'absolute', left: 290, top: 60, width: 22, height: 56, borderRadius: 6, background: 'rgba(238,245,241,0.45)'}} />
    <div style={{position: 'absolute', left: 326, top: 30, width: 22, height: 86, borderRadius: 6, background: C.onDark}} />
    </div>
  </div>
);

const Scene4 = ({frame, fps}) => {
  const t0 = T.wipe2 + 16;
  const sub = interpolate(frame, [230, 246], [0, 1], {...CL, easing: EASE_OUT});
  const line = interpolate(frame, [226, 246], [0, 1], {...CL, easing: EASE_OUT});
  const d = interpolate(frame, [236, 262], [0, 1], {...CL, easing: EASE_MOVE});
  const dotS = spring({frame: frame - 232, fps, config: {damping: 12, stiffness: 160}});
  const L = {x0: 160, x1: 1760, y: 930};
  const cards = [0, 1, 2].map((i) => {
    const s = spring({frame: frame - (222 + i * 5), fps, config: {damping: 18, stiffness: 110}});
    return {s, i};
  });
  return (
    <AbsoluteFill style={{background: C.black}}>
      <Grid color="rgba(238,245,241,0.06)" frame={frame} start={-100} />
      {/* 오른쪽: 시간선을 따라 흐르는 장면 카드 */}
      {cards.map(({s, i}) => (
        <MiniCard
          key={i}
          x={interpolate(s, [0, 1], [1980, 1220 + i * 130])}
          y={170 + i * 150}
          rot={-10 + i * 6}
          op={interpolate(s, [0, 0.4], [0, 1], CL)}
          dim={[0.35, 0.6, 1][i]}
          tone={['#111714', '#141B17', C.ink][i]}
        />
      ))}
      <div
        style={{
          ...base,
          left: 150,
          top: 210,
          fontSize: 200,
          fontWeight: 800,
          letterSpacing: '-0.035em',
          lineHeight: 1.02,
          color: C.onDark,
        }}
      >
        <div>
          <Rise frame={frame} at={t0} dur={18}>MOTION</Rise>
        </div>
        <div>
          <Rise frame={frame} at={t0 + 5} dur={18}>GRAPHICS</Rise>
        </div>
      </div>
      <div
        style={{
          ...base,
          left: 160,
          top: 700,
          fontSize: 56,
          fontWeight: 550,
          letterSpacing: '-0.02em',
          color: C.onDark2,
          opacity: sub,
          transform: `translateY(${(1 - sub) * 24}px)`,
        }}
      >
        그림에 시간을 더하면 모션그래픽입니다.
      </div>
      {/* 아래: 시간선 + 민트 점(강조 한 곳) */}
      <div
        style={{
          position: 'absolute',
          left: L.x0,
          top: L.y - 2,
          width: L.x1 - L.x0,
          height: 4,
          borderRadius: 2,
          background: 'rgba(238,245,241,0.25)',
          transform: `scaleX(${line})`,
          transformOrigin: 'left',
        }}
      />
      <div
        style={{
          position: 'absolute',
          left: L.x0,
          top: L.y - 2,
          width: (L.x1 - L.x0) * d,
          height: 4,
          background: C.onDark2,
        }}
      />
      <Diamond x={L.x0} y={L.y} size={26} color={C.onDark} scale={line} />
      <Diamond x={L.x1} y={L.y} size={26} color={C.onDark} scale={line} />
      <div
        style={{
          position: 'absolute',
          left: interpolate(d, [0, 1], [L.x0, L.x1]) - 26,
          top: L.y - 26,
          width: 52,
          height: 52,
          borderRadius: '50%',
          background: C.mint,
          transform: `scale(${dotS})`,
        }}
      />
    </AbsoluteFill>
  );
};

// ─── 전환 ────────────────────────────────────────────────────
const CircleWipe = ({frame}) => {
  const r = interpolate(frame, [T.wipe1, T.s2], [0, 2300], {...CL, easing: EASE_WIPE});
  return (
    <div
      style={{
        position: 'absolute',
        left: DOT.x1 - r,
        top: DOT.y - r,
        width: r * 2,
        height: r * 2,
        borderRadius: '50%',
        background: C.paper,
      }}
    />
  );
};

const BarWipe = ({frame}) => {
  const n = 8;
  const bw = W / n;
  return (
    <AbsoluteFill>
      {Array.from({length: n}).map((_, i) => {
        const p = interpolate(frame, [T.wipe2 + i, T.wipe2 + i + 10], [0, 1], {
          ...CL,
          easing: EASE_WIPE,
        });
        return (
          <div
            key={i}
            style={{
              position: 'absolute',
              left: i * bw - 1,
              width: bw + 2,
              top: 0,
              height: H,
              background: C.black,
              transform: `translateY(${(1 - p) * 100}%)`,
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};

export const MotionIntro = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const wipe2Done = frame >= T.wipe2 + 7 + 10;
  let scene;
  if (frame < T.s2) {
    scene = (
      <>
        <Scene1 frame={frame} fps={fps} />
        <CircleWipe frame={frame} />
      </>
    );
  } else if (frame < T.s3 + 8) {
    scene = <Scene2 frame={frame} fps={fps} />;
  } else if (!wipe2Done) {
    scene = (
      <>
        <Scene3 frame={frame} />
        {frame >= T.wipe2 && <BarWipe frame={frame} />}
      </>
    );
  } else {
    scene = <Scene4 frame={frame} fps={fps} />;
  }
  const tcColor = frame < T.wipe1 + 6 ? C.onDark2 : 'rgba(12,20,16,0.6)';
  return (
    <AbsoluteFill style={{background: C.black}}>
      {scene}
      {frame < T.wipe2 && <Timecode frame={frame} color={tcColor} />}
    </AbsoluteFill>
  );
};
