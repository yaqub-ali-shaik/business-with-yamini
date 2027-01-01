import React from "react";
import { Composition } from "remotion";
import { Bill16, FPS, TOTAL_SEC } from "./Bill16";
export const Root: React.FC = () => (
  <Composition id="Bill16" component={Bill16} durationInFrames={Math.round(TOTAL_SEC * FPS)} fps={FPS} width={1080} height={1920} />
);
