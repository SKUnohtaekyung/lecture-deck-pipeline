import {Composition, registerRoot} from 'remotion';
import {MotionIntro, DURATION, FPS} from './MotionIntro';
import {TodayVideo, DURATION as TODAY_DURATION, FPS as TODAY_FPS} from './TodayVideo';

const Root = () => (
  <>
    <Composition
      id="MotionIntro"
      component={MotionIntro}
      durationInFrames={DURATION}
      fps={FPS}
      width={1920}
      height={1080}
    />
    <Composition
      id="TodayVideo"
      component={TodayVideo}
      durationInFrames={TODAY_DURATION}
      fps={TODAY_FPS}
      width={1920}
      height={1080}
    />
  </>
);

registerRoot(Root);
