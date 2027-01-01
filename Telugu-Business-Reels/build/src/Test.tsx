import React from 'react';
import {useCurrentFrame} from 'remotion';
import {Cam} from './lib';
import {Human, Look} from './Human';
import {Auto, Street, World} from './World';
const DRIVER: Look = {kind: 'peasant', top: '#b39a68', legs: '#8a7650', feet: '#2b211a', hair: 'SimpleParted', hairCol: '#16110d'};
const RIDER: Look = {kind: 'peasant', top: '#1565c0', legs: '#2b2f3a', feet: '#222', hair: 'Buzzed'};
const H = Math.PI / 2;
export const Test: React.FC = () => {
  const f = useCurrentFrame();
  const views = [[3.2, 1.6, 3.4], [0.2, 1.9, 3.0], [-4, 2.4, 2.5], [4.5, 2.2, -1]];
  const v = views[f % 4];
  return (
    <World at={[0, 0, 0]} size={8}>
      <Street x0={-30} x1={30} seed={3} />
      <Auto pos={[0, 0, -2.2]}>
        <Human look={DRIVER} clip="Sitting_Idle_Loop" t={1} pos={[0.1, 0.42, 0]} rotY={H} />
        <Human look={RIDER} clip="Sitting_Talking_Loop" t={1} pos={[-0.86, 0.5, 0]} rotY={H} />
      </Auto>
      <Cam pos={v} look={[-0.1, 1.1, -2.2]} fov={36} />
    </World>
  );
};
