// Christmas Tent Planner — one interactive page. Data comes client-side from
// /api/plan (CHRISTMAS_PLAN joined to DIM_STORE) via React Query, so the page itself
// renders nothing from Snowflake and needs no force-dynamic (that also lets the static
// browser sample export it).

import { Planner } from '@/components/planner/planner';
import { SampleRibbon } from '@/lib/sample-ui';

export default function Home() {
  return (
    <main
      id="top"
      className="mx-auto w-full max-w-7xl space-y-6 px-4 py-6 sm:px-6 sm:py-10 lg:px-8 animate-in fade-in slide-in-from-bottom-2 duration-500 motion-reduce:animate-none"
    >
      <SampleRibbon />
      <Planner />
    </main>
  );
}
