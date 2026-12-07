# HokieSend

**HokieSend** is a cross-platform mobile and web application built for bouldering at Virginia Tech's Venture Out wall. It makes bouldering easier to learn for beginner climbers, tracks personal progression, and connects climbers in a supportive community.

## Description

Climbers can explore active routes on an interactive 3D model of the bouldering wall, log their sends, and view detailed progression analytics over time. When stuck on a problem, climbers can watch beta videos shared by others who have completed the same climb to pick up techniques and hold sequences. Users can also follow friends, exchange real-time direct messages, and receive personalized coaching feedback from an AI climbing coach based on their recent climbs.

### Key Features

- **Interactive 3D Bouldering Wall:** Browse active routes across wall sections (*Left Slab*, *Overhang*, *Right Slab*) rendered with Three.js, plus admin route placement tools.
- **Send Logging & Analytics:** Log completed climbs, track grades and attempts, and review personal progression.
- **Community Feed & Beta Videos:** Post climb updates and beta videos (uploaded directly to Backblaze B2 via presigned URLs), like and comment on posts, and browse climber profiles.
- **AI Climbing Coach:** Generate personalized training and technique feedback powered by Google Gemini based on recent logged sends.
- **Social, Real-Time Chat & Notifications:** Follow other climbers, chat via WebSocket-powered direct messages, and receive in-app and Web Push notifications.
- **Cross-Platform & Installable PWA:** Built with Expo for iOS, Android, and Web, with full Progressive Web App (PWA) support.

---

## Visuals

> _Screenshots, GIFs, and demo videos coming soon._

<!--
Add visuals here, for example:
![3D Bouldering Wall](path/to/wall-screenshot.png)
![Community Feed](path/to/feed-screenshot.png)
-->

---

## Tech Stack

| Layer | Technologies |
| --- | --- |
| **Frontend** | React Native, Expo (Expo Router), React 19, TypeScript, Three.js (`expo-gl`), `expo-video`, PWA (Service Worker & Web Manifest) |
| **Backend** | Python 3.12, FastAPI, Uvicorn, SQLAlchemy 2, Pydantic, WebSockets, JWT (`PyJWT`) & `bcrypt`, `pywebpush` |
| **Database** | PostgreSQL 18 (`postgres:18-alpine`) with auto-seeding from `db/init/schema_dump.sql` |
| **AI & Storage** | Google Gemini (`google-genai`) for AI Coach; Backblaze B2 (`boto3` S3-compatible API) for presigned video uploads |
| **Infrastructure** | Docker, Docker Compose, Kubernetes (VT CS Cloud — `cloud.cs.vt.edu`) |

### Repository Structure

```text
hokiesend/
├── backend/            # FastAPI app, API routers, WebSocket manager, DB & storage utilities
├── mobile_frontend/    # Expo / React Native / Web PWA application
├── db/init/            # PostgreSQL schema & seed dump (schema_dump.sql)
├── docker/             # Base dev Dockerfile and multi-stage production Dockerfile
├── k8s/                # Kubernetes manifests and VT CS Cloud deployment guide
├── docker-compose.yml  # Local backend + PostgreSQL orchestration
├── Makefile            # Common dev, database, and deployment commands
└── .env.example        # Environment variable template
```

---

## Usage

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/) & Docker Compose
- [Node.js](https://nodejs.org/) (v22+ recommended) & `npm`
- `make`

### 1. Configure Environment Variables

Copy the example environment file and fill in your credentials:

```bash
cp .env.example .env
```

Required variables for core functionality:
- `SECRET_KEY` — signing key for JWT authentication
- `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`, `DATABASE_URL` — PostgreSQL connection settings
- `GEMINI_API_KEY` — API key for the AI Climbing Coach

Optional variables for video uploads (Backblaze B2):
- `B2_ENDPOINT`, `B2_BUCKET`, `B2_KEY_ID`, `B2_APP_KEY` (and optionally `B2_REGION`, `B2_CORS_ORIGINS`)
- Without `B2_*` configured, the rest of the app runs normally and video upload endpoints return `503`.

### 2. Start the Backend and Database

Build the backend image and start the FastAPI + PostgreSQL containers:

```bash
make build-base
make up
```

Verify the services are running:

```bash
docker ps
```

- **Backend API:** `http://localhost:8000`
- **Interactive API Docs (Swagger):** `http://localhost:8000/docs`
- **Health Check:** `http://localhost:8000/api/health`
- **PostgreSQL:** exposed on `localhost:5433` (auto-initialized from `db/init/schema_dump.sql` on first boot)

If you configured Backblaze B2 and want to upload videos from the web app, apply CORS rules once per bucket:

```bash
make b2-cors
```

### 3. Run the Frontend

Install dependencies and launch the Expo development server:

```bash
make frontend-install
make frontend-dev
```

From the Expo CLI menu (or directly inside `mobile_frontend/`), you can open the app on:
- **Web:** `npm run web` (typically `http://localhost:8081`)
- **iOS Simulator:** `npm run ios`
- **Android Emulator:** `npm run android`
- **Physical Device:** Scan the QR code with Expo Go

> The frontend automatically resolves the local backend URL (`http://localhost:8000` on web, dev machine IP on Expo Go, `http://10.0.2.2:8000` on Android emulator). You can override it anytime by setting `EXPO_PUBLIC_API_URL`.

### Common Commands

| Command | Description |
| --- | --- |
| `make up` / `make down` | Start or stop the backend and PostgreSQL containers |
| `make shell-backend` | Open a bash shell inside the running backend container |
| `make shell-db` | Open a `psql` shell inside the PostgreSQL container |
| `make db-save` | Dump the local database into `db/init/schema_dump.sql` |
| `make db-load` | Load `db/init/schema_dump.sql` into the local database |
| `make pwa-export` | Export the static Expo Web PWA bundle to `mobile_frontend/dist` |
| `make build-prod` | Build and push the combined `linux/amd64` production image |
| `make k8s-deploy` | Sync secrets and deploy manifests to `cloud.cs.vt.edu` |
| `make k8s-update` | Rebuild/push app image and roll out an app-only update |

For full Kubernetes deployment instructions on the Virginia Tech CS Cloud, see [k8s/README.md](./k8s/README.md).

---

## Authors

Ryan Lee - Full stack engineer across frontend, backend, database, LLM integration / ryanlee.se@outlook.com

Ishaan Parikh - Frontend engineer with video data storage integration / iparikh@vt.edu
