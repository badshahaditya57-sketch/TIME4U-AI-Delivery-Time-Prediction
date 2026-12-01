# TIME4U QA Status

Last checked: 2026-12-01

## Verified

- Backend automated tests: `18 passed`.
- Backend started successfully with Uvicorn and loaded the supplied XGBoost model.
- Live HTTP smoke checks returned HTTP 200 for `/`, `/health`, `/health/model`, `/predict`, `/predictions`, `/predictions/{id}`, `/analytics/overview`, `/analytics/distribution`, `/analytics/trends`, `/analytics/breakdowns`, and `/model/importance`.
- A real prediction was saved and retrieved from SQLite; the smoke-test record was deleted after validation.
- Full-history CSV, single-prediction CSV, and prediction PDF exports returned the expected content types; the PDF began with a valid `%PDF` signature.

## Not verified / blocked in this environment

- Frontend npm dependencies could not be installed because DNS resolution for `registry.npmjs.org` failed (`EAI_AGAIN`). The initial install also exposed and this project copy fixes a trailing literal `\\n` after the JSON in `frontend/package.json`.
- `npm run build` was attempted but cannot complete without installed React/Vite and the other declared dependencies. The TypeScript errors currently reported are dominated by those missing packages and their type declarations; this is not evidence of a successful build.
- The React app could therefore not be served for end-to-end browser interaction. No claim is made that the UI has been browser-tested.

## Environment note

The saved scaler was serialized with scikit-learn 1.6.1, while the current test runtime has 1.8.0. The backend tests and inference passed here with an `InconsistentVersionWarning`. Install the pinned project requirements in a clean environment to match the artifact's serialization version.

## Next steps on a machine with npm registry access

From `frontend/`, run `npm install` and `npm run build`. Then start the backend using the documented startup script and the frontend using `npm run dev`; exercise prediction, history, analytics, and CSV/PDF export in a browser.
