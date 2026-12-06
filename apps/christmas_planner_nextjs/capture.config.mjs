// The story the static browser sample replays (scripts/capture-sample.mjs records it from the live app).
// The planner makes one call: GET /api/plan, on load and on Refresh. Everything after that (state filter,
// store detail, sleigh routes, dark mode) runs in the browser on that one answer, so there is one scene.
export default {
  appUrl: 'http://localhost:3000',
  timeZone: 'Australia/Sydney',
  scenes: [
    {
      name: 'Open the planner: every store, the three tiles and the sleigh transfer plan',
      steps: [{ get: '/api/plan' }],
    },
  ],
};
