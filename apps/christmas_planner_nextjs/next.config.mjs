import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.dirname(fileURLToPath(import.meta.url));

// NEXT_PUBLIC_SAMPLE=true (scripts/build-try.mjs only): a static export for GitHub Pages that
// replays sample-data/ in the browser. Route handlers are left out (tsx pages only) and the build
// goes to .next-try/, so `next dev`, `next build` and the Snowflake App deploy are unchanged.
const sample = process.env.NEXT_PUBLIC_SAMPLE === 'true';

export default {
  outputFileTracingRoot: root,
  turbopack: { root },
  typescript: { ignoreBuildErrors: true },
  images: { unoptimized: true },
  ...(sample
    ? {
        output: 'export',
        basePath: process.env.NEXT_PUBLIC_BASE_PATH ?? '',
        trailingSlash: true,
        pageExtensions: ['tsx'],
        distDir: '.next-try',
      }
    : { output: 'standalone' }),
};
