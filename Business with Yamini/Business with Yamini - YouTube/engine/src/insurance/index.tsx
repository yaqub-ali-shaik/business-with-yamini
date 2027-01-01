// Own entry file, so this reel never clashes with another session editing src/Root.tsx
import React from "react";
import { Composition, registerRoot } from "remotion";
import { Insurance17, FPS, TOTAL_SEC } from "./Insurance17";
registerRoot(() => <Composition id="Insurance17" component={Insurance17} durationInFrames={Math.round(TOTAL_SEC * FPS)} fps={FPS} width={1080} height={1920} />);
