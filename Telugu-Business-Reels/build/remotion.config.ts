import {Config} from '@remotion/cli/config';
import path from 'path';
const own = path.resolve(process.cwd(), 'node_modules');
Config.overrideWebpackConfig((c) => ({
  ...c,
  resolve: {
    ...c.resolve,
    modules: ['node_modules', own],
    alias: {...(c.resolve?.alias ?? {}), three$: path.join(own, 'three/build/three.module.js'), three: path.join(own, 'three')},
  },
}));
