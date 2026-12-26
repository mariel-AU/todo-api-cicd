# To-Do List API with CI/CD

A small REST API made with Python and Flask. Every push is tested automatically.
Every push to `main` that passes is also deployed automatically.

## Chosen tools

| Purpose | Tool | Why |
|---|---|---|
| CI/CD platform | GitHub Actions | Built into GitHub, where the code is stored |
| Artifact | Docker image in GitHub Container Registry | The image that was tested is the image that gets deployed |
| Deployment target | Render | Can run a Docker image and be triggered by a URL |

## What the pipeline does

`Push to main → Run tests → Build Docker image → Save image → Deploy to Render → Health check`

1. **Trigger:** starts on a push to `main` or `feature/*`, or a pull request to `main`.
2. **Test:** runs the unit tests, then the integration tests. If one fails, everything stops.
3. **Build:** creates the Docker image, starts it, and checks `/health`.
4. **Artifact:** on `main`, saves the image, labelled with the commit ID.
5. **Gate:** only `main` can deploy, and only after the steps above pass.
6. **Deploy:** calls the Render deploy hook with the new image.
7. **Verify:** checks the live `/health` until it shows the new commit ID. If it never does, the pipeline fails.

The pipeline file is `.github/workflows/ci-cd.yml`.

## How to trigger the pipeline manually

GitHub repository → **Actions** → **CI/CD** → **Run workflow** → choose `main` → **Run workflow**.

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Status and running version |
| GET | `/tasks` | List tasks |
| POST | `/tasks` | Add a task: `{"title": "Study"}` |
| GET | `/tasks/1` | Get one task |
| PATCH | `/tasks/1` | Edit: `{"done": true}` |
| DELETE | `/tasks/1` | Delete |

Tasks are kept in memory, so they are cleared when the server restarts or a new version is deployed.

## Run it on your computer (Windows, VS Code terminal)

```
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest -v
.venv\Scripts\python -m app.main
```

Then open http://localhost:8000/health

## One-time setup

**A. Push to GitHub.** Create an empty **public** repository named `todo-api-cicd`, then:

```
git init -b main
git add .
git commit -m "Add To-Do API with CI/CD pipeline"
git remote add origin https://github.com/YOUR-USERNAME/todo-api-cicd.git
git push -u origin main
```

In the **Actions** tab, jobs 1 and 2 should turn green. Job 3 is skipped until Render is set up.

**B. Make the image public.** GitHub profile → **Packages** → `todo-api-cicd` →
**Package settings** → **Change visibility** → **Public**. This lets Render download it.

**C. Create the Render service.** Render → **New** → **Web Service** → **Existing Image**.
Use this image URL, all lowercase: `ghcr.io/your-username/todo-api-cicd:latest`.
Choose the free plan if it is offered, then create it.

**D. Connect GitHub to Render.** GitHub repository → **Settings** →
**Secrets and variables** → **Actions**:

- **Secrets** tab: `RENDER_DEPLOY_HOOK` = the deploy hook URL from the Render service's Settings page. Keep it private.
- **Variables** tab: `RENDER_URL` = your live address, such as `https://todo-api-cicd.onrender.com`

**E. Test it.** Run the pipeline manually. All three jobs should be green.

## Live demo

1. Open the live `/health` page and point out the version.
2. In `app/main.py`, change `"To-Do List API"` to `"To-Do List API v2"`.
3. Run `git add .`, then `git commit -m "Update home message"`, then `git push`.
4. Show the three jobs running in the **Actions** tab.
5. Refresh the live site: the message and the version have changed.

Optional: on a `feature/break-test` branch, change a test so it fails and push it.
The pipeline stops at job 1, so nothing is built or deployed.
