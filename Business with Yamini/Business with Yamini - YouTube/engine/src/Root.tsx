import React from "react";
import { Composition } from "remotion";
import { IplVideo, FPS, TOTAL_SEC } from "./ipl/timeline";
import { Gold14, FPS as GFPS, TOTAL_SEC as GSEC } from "./gold/Gold14";
import { Flight15, FPS as FFPS, TOTAL_SEC as FSEC } from "./flight/Flight15";
import { PhonePeVideo, FPS as PFPS, TOTAL_SEC as PSEC } from "./phonepe/timeline";

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="IPL" component={IplVideo} durationInFrames={Math.round(TOTAL_SEC * FPS)} fps={FPS} width={1920} height={1080} />
    <Composition id="Flight15" component={Flight15} durationInFrames={Math.round(FSEC * FFPS)} fps={FFPS} width={1080} height={1920} />
    <Composition id="Gold14" component={Gold14} durationInFrames={Math.round(GSEC * GFPS)} fps={GFPS} width={1080} height={1920} />
    <Composition id="PhonePe" component={PhonePeVideo} durationInFrames={Math.round(PSEC * PFPS)} fps={PFPS} width={1920} height={1080} />
  </>
);
