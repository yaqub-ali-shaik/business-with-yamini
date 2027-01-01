import React from 'react';
import {Composition} from 'remotion';
import {RAPIDO_TOTAL, RapidoReel} from './Rapido';
import {Test} from './Test';
import {PHONEPE_TOTAL, PhonePeReel} from './PhonePe';
import {EMI_TOTAL, EmiReel} from './emi/EmiReel';
import {EMI3_TOTAL, EmiV3} from './emi/EmiV3';
export const Root: React.FC = () => (
  <>
    <Composition id="Test" component={Test} durationInFrames={4} fps={30} width={1080} height={1920} />
    <Composition id="Rapido" component={RapidoReel} durationInFrames={Math.round(RAPIDO_TOTAL * 30)} fps={30} width={1080} height={1920} />
    <Composition id="PhonePe" component={PhonePeReel} durationInFrames={Math.round(PHONEPE_TOTAL * 30)} fps={30} width={1080} height={1920} />
    <Composition id="EmiV3" component={EmiV3} durationInFrames={Math.round(EMI3_TOTAL * 30)} fps={30} width={1080} height={1920} />
    <Composition id="Emi" component={EmiReel} durationInFrames={Math.round(EMI_TOTAL * 30)} fps={30} width={1080} height={1920} />
  </>
);
