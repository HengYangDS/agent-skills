import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';

export const Title = () => {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [0, 30], [0, 1]);
  return <AbsoluteFill style={{ opacity, background: '#111', color: '#fff', justifyContent: 'center', alignItems: 'center', fontSize: 80 }}>Q4 Review</AbsoluteFill>;
};
