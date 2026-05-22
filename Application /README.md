# testpenn — project overview & AI navigation

This repository contains a small web app. Files in the root include `index.html`, `script.js`, `style.css`, `service-worker.js`, `offline.html`, and `manifest.json`.

## AI navigation instructions (for automated assistants)

Follow these concise steps when exploring or modifying this workspace.

1. Workspace root
   - Start at the repository root: `/workspaces/testpenn`.

2. Open the active file
   - Open whichever file is active in the editor first before making edits.

3. Search & discover
   - List top-level files: `ls -la` or `tree -a -L 2`.
   - Find code, TODOs, or patterns: `rg 'TODO|fixme|API_KEY' -n` or `grep -R "pattern"`.

4. Environment variables (secrets)
   - A safe example env is provided in `.env.example`.
   - Never commit real secrets. Create a local `.env` by running:

     ```bash
     cp .env.example .env
     # then edit .env and set the real API_KEY
     ```

   - To load variables into the current shell (temporary):

     ```bash
     source .env
     ```

   - The repo ignores `.env` (see `.gitignore`). Commit only `.env.example`.

5. Running & testing
   - This is a static web project. Open `index.html` in a browser or use a simple static server such as `python3 -m http.server 8000` from the repo root.

6. Changing files
   - Make minimal, focused edits. Show diffs and list filepaths when you respond.
   - If you change behavior, add or update a tiny test or a short manual verification step in the README.

7. PR & commit guidance
   - Keep commits small and focused.
   - Do not include `.env` or secrets in any commit.

8. If you need clarification
   - Ask which file(s) to open, which tests to run, or whether you should add runtime env wiring.

## Environment file

The repository contains `.env.example` with a placeholder API key. Example:

```
API_KEY=your_api_key_here
```

Copy to `.env` and replace the placeholder with your real key. The `.env` file is ignored by Git.

## Quick try-it commands

From the repo root:

```bash
# copy example env and edit
cp .env.example .env
${EDITOR:-vi} .env

# run a quick static server (open http://localhost:8000)
python3 -m http.server 8000
```

## Files added/changed

- `.env.example` — example env containing `API_KEY` placeholder.
- `.gitignore` — added `.env` to ignore local secrets.
- `README.md` — this file: project overview and AI-focused navigation.

Note about icons

- This project expects a logo at `icons/logo.png`. You mentioned you only have a 500x500 PNG — that's fine. Place your `logo.png` (500x500) at `/workspaces/testpenn/icons/logo.png`. The app and manifest now reference this file.
- If you want broader platform compatibility (iOS home screen, Android maskable icons) I can generate resized PNGs (192×192 and 512×512) and update the manifest. Tell me if you want me to add them.

Serverless proxy & environment variable (OpenRouter)

- To keep API keys secret, the client now calls a serverless proxy at `/api/proxy` instead of embedding the `OPENROUTER_KEY` in `script.js`.
- On Vercel: set the `OPENROUTER_KEY` environment variable in your project Settings → Environment Variables. The serverless function (`api/proxy.js`) will read it from `process.env.OPENROUTER_KEY`.
- Locally: you can use a `.env` file and a dev server that injects env into serverless functions. For local testing, install `vercel` CLI and run `vercel dev`, and put your key in `.env` (do not commit it).

Example Vercel CLI steps to add the secret:

```bash
vercel env add OPENROUTER_KEY production
vercel env add OPENROUTER_KEY preview
vercel env add OPENROUTER_KEY development
```

The client (`script.js`) now posts the image payload to `/api/proxy`. The proxy forwards the request to OpenRouter with the key from the environment and returns the response to the client.

## Notes

- Assumption: this repository is a static web app. If you want runtime wiring (e.g., server-side code reading `process.env.API_KEY`) tell me which file or runtime to modify and I will implement it.
- If you want the assistant to set the API key into a runtime config file (not an env), state the target file and whether it should be committed.
