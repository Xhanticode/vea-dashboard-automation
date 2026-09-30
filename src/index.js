// VEA Group Dashboard — Worker entry point.
//
// Today this just serves the static dashboard (built by Live Dashboard/build_dashboard.py)
// straight from the assets binding. This is the extension point for Tier 2: once the
// Google Ads / Meta / GA4 credentials are wired in, add routes here (e.g. `/api/data`) that
// call those APIs directly and return fresh JSON, falling through to ASSETS for everything else.
export default {
  async fetch(request, env) {
    return env.ASSETS.fetch(request);
  },
};
