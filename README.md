# VerseVerse Monorepo (Backend + Mobile, App-Store Ready Skeleton)

- `backend/` — FastAPI service (diffs, timeline, events, term analytics). PD providers wired; modern providers via keys.
- `mobile/` — Expo React Native app (Diff, Timeline, Events, Providers). Edit `mobile/app.json` → `expo.extra.apiUrl` to point at your backend.
- Replit-ready backend: `replit.nix` + `.replit` in repo root.

## Local backend
```
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Mobile
```
cd mobile
npm install -g expo-cli eas-cli
npm install
# Set backend URL in app.json -> expo.extra.apiUrl (use your Replit URL for mobile testing)
expo start
```
Builds:
```
eas build -p android
eas build -p ios
```
Configure bundle IDs in `mobile/app.json`.

## Legal
Public-domain texts (KJV/ASV/WEB) are fetched via Bible-API.com. ESV requires an API key. Other modern translations require licensed APIs; this code does not bypass licensing.
