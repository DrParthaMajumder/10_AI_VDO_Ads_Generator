# AI Video Ads Generator (Frontend)

Next.js (App Router) frontend for generating AI ad scripts and producing avatar videos.

## How it works

1) **Authentication**  
   - Users sign in/up with Clerk. Middleware (`src/proxy.ts`) protects all routes except `/`, `/sign-in*`, `/sign-up*`.

2) **Create Project**  
   - On `/dashboard/createAd`, the user enters a topic.  
   - Frontend calls `POST /generate-scripts` (backend LLM) → receives 3 scripts.  
   - Frontend saves the chosen script and metadata via `POST /save-video-script` to the backend.

3) **Configure & Generate Video**  
   - User is routed to `/dashboard/createAd/[videoId]`.  
   - Frontend loads the project (`GET /get-video-script?id=...`).  
   - User selects a script, avatar, voice, and uploads a background image (`POST /upload-imagekit`).  
   - Frontend triggers async video generation via `POST /generate-avatar-video-inngest`.  
   - (Optional) Frontend can poll `GET /get-video-status?id=<video_data_id>` until the video is ready.

4) **State Management**  
   - Zustand (`src/app/store/userStore.ts`) holds backend user records for the session.

This flow keeps the UI responsive while the backend processes long‑running HeyGen video generation in the background.

## Tech Stack

- **Framework**: Next.js 16.1.1 (App Router, Turbopack in dev)
- **Auth**: Clerk (`@clerk/nextjs`) with middleware route protection
- **State**: Zustand for lightweight client-side state
- **HTTP**: Axios for backend API calls
- **UI**: TailwindCSS v4 + Framer Motion + Lucide React icons
- **Fonts**: Google Fonts (Roboto, Roboto Slab) via next/font
- **TypeScript**: Full type safety
- **Tooling**: ESLint, Next.js built-in linting

## Project Structure

```
frontend/
├── package.json                      # Dependencies and scripts
├── next.config.ts
├── tailwind.config.ts
├── tsconfig.json
├── .env.local                        # Clerk keys (not committed)
├── .gitignore
├── README.md
└── src/
    ├── proxy.ts                      # Clerk middleware (route protection)
    ├── app/
    │   ├── layout.tsx                # Root layout (ClerkProvider + Header/Footer + fonts)
    │   ├── page.tsx                  # Landing page
    │   ├── globals.css
    │   ├── _components/              # Landing page components
    │   │   ├── Header.tsx
    │   │   ├── Footer.tsx
    │   │   ├── HeroSection.tsx
    │   │   └── FeaturesSection.tsx
    │   ├── (auth)/
    │   │   ├── sign-in/[[...sign-in]]/page.tsx
    │   │   └── sign-up/[[...sign-up]]/page.tsx
    │   ├── dashboard/
    │   │   ├── layout.tsx            # Dashboard layout (sidebar + main)
    │   │   ├── page.tsx              # Dashboard home (syncs user to backend on load)
    │   │   ├── _components/
    │   │   │   ├── DashboardSidebar.tsx
    │   │   │   ├── CreateAd.tsx
    │   │   │   ├── VideoList.tsx
    │   │   │   └── HeroSection.tsx
    │   │   └── createAd/
    │   │       ├── page.tsx          # Topic input + script generation + save project
    │   │       └── [videoId]/
    │   │           ├── page.tsx      # Configure avatar/voice/background + trigger generation
    │   │           └── _components/
    │   │               ├── VideoScript.tsx
    │   │               ├── AvaterList.tsx
    │   │               ├── VoiceList.tsx
    │   │               └── BackgroundImageUploader.tsx
    │   └── store/
    │       └── userStore.ts          # Zustand store for backend user records
```

## Backend Integration

The frontend calls the backend directly (hardcoded for development). Key endpoints used:

- `POST http://127.0.0.1:8000/generate-scripts` – LLM script generation
- `POST http://127.0.0.1:8000/save-video-script` – Persist project to Supabase
- `GET http://127.0.0.1:8000/get-video-script?id=...` – Load project
- `GET http://127.0.0.1:8000/avatars` – List HeyGen avatars
- `GET http://127.0.0.1:8000/voices` – List HeyGen voices
- `POST http://127.0.0.1:8000/upload-imagekit` – Upload background image
- `POST http://127.0.0.1:8000/generate-avatar-video-inngest` – Trigger async video generation
- `GET http://127.0.0.1:8000/get-video-status?id=...` – Poll generation status
- Users API (`/users/`, `/users/email/{email}`) – Sync Clerk user to backend

**Production note**: Move `http://127.0.0.1:8000` to an environment variable (`NEXT_PUBLIC_BACKEND_URL`) and consider an API client wrapper to avoid duplication and to attach auth headers if needed.

## Authentication model

- Clerk protects non-public routes via middleware in `src/proxy.ts`.
- The frontend currently creates/reads a matching backend user record by calling:
  - `POST http://127.0.0.1:8000/users/` (create if missing)
  - `GET http://127.0.0.1:8000/users/email/{email}` (fetch)

Note: The backend currently does not verify Clerk tokens. For production, you would validate Clerk JWTs server-side and authorize access per user.

## Local Development

### 1) Install dependencies

```bash
npm install
```

### 2) Configure Clerk environment variables

Create `frontend/.env.local` with your Clerk keys (values come from the Clerk dashboard):

```bash
NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=...
CLERK_SECRET_KEY=...
NEXT_PUBLIC_CLERK_SIGN_IN_URL=/sign-in
NEXT_PUBLIC_CLERK_SIGN_UP_URL=/sign-up
NEXT_PUBLIC_CLERK_AFTER_SIGN_IN_URL=/dashboard
NEXT_PUBLIC_CLERK_AFTER_SIGN_UP_URL=/dashboard
```

### 3) Run the app

```bash
npm run dev
```

Open `http://localhost:3000`.

## Typical User Flow

1) User signs up/signs in with Clerk.
2) User goes to `/dashboard/createAd` and enters a topic.
3) Frontend calls backend `POST /generate-scripts`.
4) Frontend saves the generated scripts via `POST /save-video-script`.
5) User is routed to `/dashboard/createAd/[videoId]` to select:
   - script
   - avatar
   - voice
   - background image (uploaded via `POST /upload-imagekit`)
6) Frontend triggers async video generation via `POST /generate-avatar-video-inngest`.
7) (Optional UI step) Frontend can poll backend `GET /get-video-status?id=<video_data_id>` until completed.

## Scripts

- `npm run dev` - start dev server (turbopack)
- `npm run build` - production build
- `npm run start` - start production server
- `npm run lint` - run ESLint

## Production improvements (frontend)

- Use `NEXT_PUBLIC_BACKEND_URL` for backend base URL across all calls.
- Create a small API client wrapper to centralize axios configuration, error handling, and auth headers.
- Add loading/error UX for async video generation status polling.
- Consider Next.js API routes as a BFF to hide backend URLs and attach Clerk JWTs to backend requests.
- Add proper TypeScript types for backend API responses.
- Add unit tests for components and integration tests for key flows.
- Optimize images and fonts for performance (next/image, font optimization).
- Add telemetry/error tracking (e.g., Sentry, Vercel Analytics).
---
**Developer:** Dr Partha Majumder
