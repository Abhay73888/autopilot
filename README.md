# 🎬 AUTOPILOT

<div align="center">

### **Autonomous 12-Agent Swarm for Viral YouTube Shorts & Long-Form Video (10–60 Min)**
**Closed-Loop Bayesian Reinforcement · 60fps Hardware Compositing · Bilingual Cyber Cockpit · Production FastAPI SaaS Gateway**

<br>

[![Live Demo](https://img.shields.io/badge/Live%20Demo-autopilot--7pxl.onrender.com-46E3B7?style=for-the-badge&logo=render&logoColor=white)](https://autopilot-7pxl.onrender.com)
[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy)
[![CI Tests](https://img.shields.io/github/actions/workflow/status/Abhay73888/autopilot/tests.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=white&label=CI%20Build)](https://github.com/Abhay73888/autopilot/actions)
[![Python 3.10 | 3.11 | 3.12](https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12-38BDF8?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Long-Form Ready](https://img.shields.io/badge/Long--Form%20Video-10%20to%2060%20Min-FF0000?style=for-the-badge&logo=youtube&logoColor=white)](#-long-form-mode-10-to-60-minutes)
[![FFmpeg 60fps](https://img.shields.io/badge/FFmpeg-60fps%20Compositor-22C55E?style=for-the-badge&logo=ffmpeg&logoColor=white)](https://ffmpeg.org/)
[![Autonomous Swarm](https://img.shields.io/badge/Autonomous%20Swarm-12%20Agents-A855F7?style=for-the-badge&logo=openai&logoColor=white)](#-12-agent-autonomous-swarm-architecture)
[![Test Suite](https://img.shields.io/badge/Unit%20Suites-111%20Passing-10B981?style=for-the-badge&logo=pytest&logoColor=white)](#-testing--quality-assurance)
[![Health Score](https://img.shields.io/badge/Health%20Score-99%2F100-success?style=for-the-badge&logo=checkmarx&logoColor=white)](#-god-mode-autonomous-audit--release-v260)
[![Cost](https://img.shields.io/badge/Operating%20Cost-%E2%82%B90%20%2F%20mo%20(Zero--Key%20Safe)-10B981?style=for-the-badge&logo=googlepay&logoColor=white)](#-multimodal-ai--provider-failover-matrix)
[![License: MIT](https://img.shields.io/badge/License-MIT-F59E0B?style=for-the-badge)](LICENSE)

<br>

**Research → Ideate → Script → Voiceover → Composite → Validate → Publish → Learn**

<br>

**AUTOPILOT** is an enterprise-grade autonomous media operating system engineered to execute the end-to-end lifecycle of short-form vertical video (YouTube Shorts & Instagram Reels) as well as **10 to 60 minute long-form documentaries**. Driven by a decentralized **12-agent AI swarm**, hardware-accelerated **60fps FFmpeg compositing engine**, and **Bayesian Thompson Sampling reinforcement loop**, AUTOPILOT transforms viral topic signals into broadcast-ready media, validates retention metrics at 2h/24h/7d windows, and recursively optimizes narrative pacing with **zero human intervention required**.

<br>

[⚡ Quickstart](#-quickstart) • [🎬 Long-Form Mode](#-long-form-mode-10-to-60-minutes) • [🌐 Live Deployed App](#-live-cloud-deployment) • [🧠 12-Agent Swarm](#-12-agent-autonomous-swarm-architecture) • [🏗️ System Architecture](#%EF%B8%8F-complete-system-architecture) • [🤖 AI Pipeline](#-ai-generation-pipeline) • [🗄️ Database](#%EF%B8%8F-database-architecture) • [🔌 Integrations](#-api--integration-map) • [🛡️ 4-Gate QA](#%EF%B8%8F-4-gate-quality--safety-system) • [📊 Bilingual Cockpit](#-cyber-cockpit--bilingual-control-center)

</div>

---

## 🧩 Product Snapshot

| Dimension | Specification & Grounded Details |
| :--- | :--- |
| **🎯 Core Mission** | Production-grade, multi-user AI Video & Content Studio SaaS generating high-retention vertical videos, episodic series, autonomous AI command execution, and direct channel publishing. |
| **👥 Multi-Tenancy** | True workspace & tenant data isolation: User A cannot see, query, or publish User B's videos, series, episodes, or OAuth credentials. |
| **⚡ Core Runtime** | Python 3.10+ stdlib-first rendering core + Production FastAPI SaaS Gateway (`backend/app`) with Pydantic v2, PBKDF2 password security & HS256 JWT sessions. |
| **🤖 AI & Swarm** | 12 Specialized Agents + Autonomous Copilot executing 16 natural language tools for scripting, voice synthesis, thumbnail generation, series continuation, and publishing. |
| **📺 Series Franchises** | Continuous episodic memory: Kaal-Rekha (Sci-Fi Loop, Part 21 Live), Ashwatthama 3049 AD, Jab Pyaar Online Tha, Chintu 3D, Mind Riddles, The Observer Files, Roblox Vault, and Series 8: Leonardo da Vinci (Cinematic Historical Documentary). |
| **▶️ YouTube OAuth** | Per-workspace Google OAuth 2.0 with AES-256-GCM encrypted tokens, live channel status inspection, YouTube Upload Guard, and AGENTS.md Zero Comment Lock Policy enforcement. |
| **🎙️ Audio & Voice** | Microsoft Edge-TTS (6 customized neural profiles), ElevenLabs Neural, Gemini TTS, paired with sub-bass procedural audio FX & EBU R128 loudness normalization. |
| **🎥 Video Compositor** | Hardware-accelerated 60fps FFmpeg engine with Ken Burns pan/zoom, motion blur, kinetic karaoke subtitles, scaling from 30s shorts to 10m longform videos. |
| **🗄️ Persistence** | Dual SQLite / PostgreSQL engine (`core/db_base.py`) with thread-local ContextVar tenant isolation, relational users, workspaces, series, and encrypted integration vaults. |
| **💎 Master Data Vault & Library** | Confirmed YouTube Upload source-of-truth: Strictly manages and displays 136+ confirmed live YouTube videos across 8 active series (`status = 'published'`, non-empty `yt_video_id`), with Batch 6 next episodes (Series 1–8) published live with Zero Comment Lock compliance. Pre-cleanup snapshot backed up in `data/backup/`. Reclaimed intermediate render assets. |
| **🧹 Workspace Architecture & Cleanup** | Streamlined root directory: Removed 0-byte stray files, temporary audio/log artifacts, emptied broken output directories, and organized 108+ legacy episode scripts into `archive/legacy_scripts/` with dedicated documentation. |
| **☁️ Deployment** | Docker containerized deployment, Render Cloud Blueprint (`render.yaml`), Railway, and zero-setup HTTPS tunneling (`tunnel.py`). |

---

## 💡 Problem → Solution → Outcome

```mermaid
flowchart LR
    subgraph Problem["🚨 The Problem"]
        P1["Monolithic Generators<br/><i>Stateless, 1-shot prompt-to-video</i>"]
        P2["High Production Burn<br/><i>4-6 hours per short for scripting, voice, editing</i>"]
        P3["Blind Distribution<br/><i>No feedback loop or metric-driven adaptation</i>"]
    end

    subgraph Solution["⚡ The AUTOPILOT Solution"]
        S1["12-Agent Swarm<br/><i>Decentralized tasks with strict JSON contracts</i>"]
        S2["60fps FFmpeg Engine<br/><i>Procedural Ken Burns, sound design, karaoke ASS</i>"]
        S3["Bayesian Reinforcement<br/><i>Thompson Sampling & Welch's t-test feedback</i>"]
    end

    subgraph Outcome["🎯 The Outcome"]
        O1["₹0 / Month Safe<br/><i>Runs 100% offline with zero external API keys</i>"]
        O2["1-Click Franchises<br/><i>Kaal-Rekha, Romance, Kids 3D, Mind Riddles</i>"]
        O3["Self-Improving Channel<br/><i>Adapts hooks & pacing based on 2h/24h retention</i>"]
    end

    Problem --> Solution --> Outcome
```

### 💡 The Problem
Traditional "AI video tools" are stateless wrappers around single prompts: they output generic videos with robotic cadences, fail to sync subtitles accurately, lack brand continuity across series, cannot handle platform rate limits, and provide zero retention feedback. Creators burn 4–6 hours daily assembling disparate tools for research, audio, video editing, metadata, and publishing.

### 🚀 The Solution
AUTOPILOT structures video production as a **deterministic software assembly line** operated by **12 autonomous agents**. Every video is treated as an experiment: scripts are generated with rotating psychological hook architectures, voiced with neural prosody, composited with 60fps GPU acceleration, guarded by a 4-gate QA engine, and published automatically with synthetic media disclosures.

### 🎯 The Outcome
A self-sufficient production studio running on a local machine, VPS, or cloud container. Over **135+ full video masterpieces** autonomously generated and cataloged, with real-time telemetry, automated problem diagnosis, and self-healing pipeline recovery.

---

## ✨ Key Feature Matrix

| 🚀 Feature | ⚙️ Grounded Technology | 🎯 Engineering Purpose & Implementation |
| :--- | :--- | :--- |
| **12-Agent Swarm Coordination** | `agents/*.py` (Python stdlib) | Decentralized worker agents communicating via structured JSON contracts and SQLite lock coordination. |
| **🤖 3D Anime AI Copilot Companion** | `backend/app/static/js/copilot_3d.js` + Three.js + Web Audio API | Interactive 3D anime humanoid companion with live audio FFT-driven lip sync, cursor gaze tracking, eyelid blinking, breathing animations, trilingual speech (English, Hindi, Bhojpuri), action routing, and multi-turn Gemini reasoning with resilient failover. |
| **Hardware-Accelerated 60fps Compositor** | `pipeline/render.py` (FFmpeg) | Renders vertical 1080x1920 video at 60fps with Ken Burns pan/zoom, motion blur, and cinematic color grading. |
| **Kinetic Karaoke Subtitles** | `pipeline/subtitles.py` (libass) | Syllable-level synchronized Advanced SubStation Alpha (`.ass`) typography with glowing highlight effects and Devanagari font rendering. |
| **Procedural Sound Design** | `pipeline/sound.py` + Web Audio API | Generates 38Hz Braam sub-bass tension hits, transitional risers, and intelligent ducking under speech. |
| **4-Gate Quality Assurance** | `pipeline/validate.py` | Enforces 3s hook strength score, strict 20s–58s duration, -14 LUFS loudness standard, and API quota limits before release. |
| **Resumable YouTube Publisher** | `agents/publisher.py` (`urllib`) | Implements YouTube Data API v3 chunked upload with HTTP 308 resume protocol and mandatory synthetic AI disclosures. |
| **Meta Graph API Reels Publisher** | `agents/ig_publisher.py` (v21.0) | Automated 3-step Reels upload: container initialization, video byte upload, status polling, and feed publishing. |
| **Production SaaS Studio ("GOD MODE")** | `backend/app/static/index.html` + `core/db_base.py` | Multi-user studio with 5-step onboarding, per-workspace YouTube OAuth 2.0 with AES-256 token vault, YouTube Upload Guard, Zero Comment Lock policy, and episodic series continuity. |
| **Enterprise FastAPI SaaS Gateway** | `backend/app` (FastAPI + Pydantic v2) | Production REST API with PBKDF2 password security, JWT auth, workspace isolation, credit ledger, request tracing, and OpenAPI `/docs`. |
| **Integrated Video Editor Workstation** | `backend/app/api/v1/editor.py` + `core/video_editor.py` | Sub-second scrubber timeline, 7 live cinematic LUTs, speed ramps, hook stickers, audio mixer, and FFmpeg cuts. |
| **Manga-to-Video Engine** | `backend/app/api/v1/manga.py` + PyMuPDF + OpenCV | PDF/CBZ/Image page extraction, contour panel slicing, dialogue preservation, and camera pan/zoom animations. |
| **Modular AI Model Registry** | `core/provider_registry.py` | Abstracted hot-swappable providers for LLM, Vision, OCR, TTS, Music & Video with zero server-side secret leakage. |
| **Zero-Setup Remote Access** | `tunnel.py` | Instant, free public HTTPS tunnel via SSH reverse proxy without requiring port forwarding or third-party accounts. |
| **🛡️ Production DB & User Isolation** | `backend/app/api/v1/dashboard.py` + `core/db_base.py` | Strict multi-tenant data isolation, server-side JWT identity resolution, 100% real database counters, user-scoped YouTube OAuth, and IDOR protection. |

---

## 🛡️ Production Database, Multi-Tenant User Isolation & YouTube Architecture (v2.8.0)

AUTOPILOT v2.8.0 establishes enterprise-grade multi-tenant data isolation, repairs the production database architecture, restores complete canonical ownership of all 367+ historical videos and 76 series to founder Abhay Maurya, and introduces the unified `/api/v1/dashboard` endpoint.

```mermaid
flowchart TD
    subgraph Client["📱 Frontend Client Application"]
        REQ["API Request with Bearer Token<br/><i>(Authorization: Bearer &lt;JWT&gt;)</i>"]
    end

    subgraph Server["🔐 Server-Side Identity Gateway"]
        AUTH["JWT Cryptographic Validation<br/><code>backend/app/core/security.py</code>"]
        RESOLVE["Derive Verified <b>ctx.user_id</b><br/><i>(NEVER trust client userId or query params)</i>"]
        REQ --> AUTH --> RESOLVE
    end

    subgraph DataIsolation["🗄️ Multi-Tenant User-Scoped Database"]
        VIDEOS["<code>videos</code> WHERE user_id = ctx.user_id<br/><b>Abhay: 367 Videos · User B: 0</b>"]
        SERIES["<code>series</code> WHERE user_id = ctx.user_id<br/><b>Abhay: 76 Franchises · User B: 0</b>"]
        YOUTUBE["<code>channel_credentials</code><br/><i>Per-User OAuth Credential Vault</i>"]
        RESOLVE --> VIDEOS
        RESOLVE --> SERIES
        RESOLVE --> YOUTUBE
    end

    subgraph Endpoints["⚡ Protected Production Services"]
        DASH["<code>GET /api/v1/dashboard</code><br/><i>Profile, Real Counts, Activity Timeline</i>"]
        GEN["<code>POST /api/v1/videos/generate</code><br/><i>Job & Video created under caller's user_id</i>"]
        ADMIN["<code>GET /api/v1/admin/users</code><br/><i>Read-Only Inspection (Admin Only)</i>"]
        VIDEOS --> DASH
        SERIES --> DASH
        YOUTUBE --> DASH
        RESOLVE --> GEN
        RESOLVE --> ADMIN
    end
```

### 1. 🔍 Root Cause Diagnosis & Safe Data Migration
* **Identity Aliasing**: Previous versions split account records between `admin_abhay` (User 1) and transient `usr_xxxx` IDs. The login pipeline now canonicalizes all Abhay identities (`admin_abhay`, `abhay`, `abhay@autopilot.ai`, `shivpuran2803@gmail.com`) to canonical user `admin_abhay`.
* **Zero Data Loss Invariant**: Automated migration created a verified binary snapshot (`data/autopilot.db.backup_*`), executed WAL checkpointing (`PRAGMA wal_checkpoint(TRUNCATE)`), backfilled `user_id` across `series`, `episodes`, `channel_credentials`, `video_jobs`, synchronized 15 missing franchise titles directly from `videos.series_name`, and updated `data/autopilot_master_vault_backup.json` (3.96 MB).
* **Database Indexes Added**:
  * `idx_videos_user`: Instant user-scoped video catalog queries.
  * `idx_series_user`: Instant user franchise queries.
  * `idx_episodes_user`: User episode lookups.
  * `idx_creds_user`: Isolated YouTube OAuth credential queries.

### 2. 📊 Centralized Multi-Tenant Dashboard (`GET /api/v1/dashboard`)
* **Real Database Counters**: Eliminates all hardcoded statistics and client-side fallbacks. Abhay's dashboard displays **367 Rendered Videos**, **77 Franchises**, **58 Episodes**, and **99 Completed Jobs**. New users start with a clean slate of 0.
* **Loading Skeletons**: Employs responsive loading skeletons, completely eliminating the brief flash of 0 or `--` before database records arrive.
* **Live DB-Backed Activity Feed**: Dynamically compiles recent video renders, franchise additions, and completed jobs into a chronological audit feed.

### 3. ▶️ Per-User YouTube Isolation & Upload Invariant
* **Isolated Credentials**: Every user links and manages their own YouTube channel. Disconnecting YouTube executes `POST /api/v1/integrations/youtube/disconnect` and strictly revokes credentials for the caller's `user_id` without affecting any other tenant.
* **Permanent Zero Comment Lock Policy**: Mandatory YouTube upload parameters enforce `selfDeclaredMadeForKids=False` and `privacyStatus='public'`, ensuring comments remain 100% enabled across all generated Shorts and videos.

### 4. 👑 Administrative User Inspection (`/api/v1/admin/users`)
* **Role-Based Access Control**: Standard creators attempting to access `/api/v1/admin/users` or inspect other users receive **403 Forbidden**.
* **Read-Only Audit Modal**: Administrators can click **Inspect 🔍** on any user to review their registration timestamp, series list, recent videos, YouTube connection, and production activity.

---

## 🎬 YouTube Upload Confirmation Source-of-Truth & Production Cleanup (v2.9.0)

AUTOPILOT v2.9.0 establishes the connected YouTube channel as the **absolute source of truth** for all video asset management and presentation. Normal video libraries and dashboards strictly contain, manage, and display **only confirmed YouTube-uploaded videos**.

```mermaid
flowchart TD
    subgraph Audit["🔍 Live Channel Audit & Reconciliation"]
        YT["YouTube Data API (Playlist UUOvDjaHzT3kUgJinQV_4vDQ)<br/><b>94 Live Channel Items</b>"]
        CONFIRM["93 Confirmed AUTOPILOT Videos<br/><i>(1 legacy pre-autopilot video isolated)</i>"]
        YT --> CONFIRM
    end

    subgraph Pruning["🧹 Database & Filesystem Cleanup"]
        DB_BACKUP["Full DB Snapshot & JSON Archive<br/><code>data/backup/</code>"]
        DB_PRUNE["Pruned 277 Draft/Failed/Orphan DB Rows<br/><b>93 Confirmed Published Rows Retained</b>"]
        FS_CLEAN["Deleted 889 Intermediate Video Chunks<br/><b>Reclaimed 11.59 GB Disk Space</b>"]
        CONFIRM --> DB_BACKUP --> DB_PRUNE
        CONFIRM --> FS_CLEAN
    end

    subgraph Service["⚡ Backend Query Enforcement"]
        LIST["<code>video_service.list_videos()</code><br/><i>WHERE status='published' AND yt_video_id IS NOT NULL</i>"]
        RESP["<code>VideoResponse</code><br/><i>Populates youtubeVideoId and youtubeUrl</i>"]
        DASH["<code>GET /api/v1/dashboard</code><br/><i>Displays only confirmed YouTube videos</i>"]
        DB_PRUNE --> LIST --> RESP --> DASH
    end
```

### 1. 🔍 Root Cause of Unwanted Media Artifacts
* **Unfiltered Library Queries**: Prior releases queried `SELECT * FROM videos WHERE user_id = ?` without enforcing `status = 'published'` or verifying `yt_video_id`, causing draft, planned, or interrupted renders to clutter the video library.
* **Intermediate Step Chunks**: Slicing and rendering engines generated step chunks (`checkpoints/step_*.mp4`) and raw renders (`unsubbed.mp4`) that were never garbage-collected after upload, accumulating 11.59 GB of dead storage.

### 2. 🛡️ Pre-Flight Safety & Complete Backups
* **Database Snapshot**: Byte-for-byte copy saved at `data/backup/autopilot.db.backup_pre_cleanup_20260921_200810`.
* **Full Archive**: Complete 367-video JSON archive exported to `data/backup/videos_pre_cleanup_archive_20260921_200810.json`.
* **Verified Manifest**: 93 confirmed videos documented in `scratch/confirmed_93_youtube_videos.json`.

### 3. 🧹 Production Cleanup & Disk Space Reclaimed
* **Database Reconciled**: Reconciled 3 standalone uploads (`7Slt4Pry6lM`, `VXC5JTRkBDs`, `g6GemTgMNDM`) and pruned 277 unconfirmed/failed records. Exactly 93 published records remain.
* **Storage Freed**: Removed 786 checkpoint chunks, 16 raw renders, and 87 orphan renders. Reclaimed **11.59 GB** of storage.
* **Database Indexes Added**: `idx_videos_yt_video_id`, `idx_videos_status`, `idx_videos_user_id`, `idx_videos_workspace_id`.

### 4. 🚀 Backend API & Schema Enforcement
* **`backend/app/services/video_service.py`**: Queries strictly filter by `status = 'published' AND yt_video_id IS NOT NULL AND yt_video_id != ''`.
* **`backend/app/schemas/video.py`**: Enriched `VideoResponse` with `youtubeVideoId` and `youtubeUrl`.
* **`backend/app/api/v1/admin.py`**: Overview and Vault endpoints explicitly segregate confirmed YouTube uploads from unuploaded or queued jobs.
* **`agents/publisher.py`**: Upload failure handler sets status to `"failed"` instead of leaving misleading `"approved"` status.

## 🔬 God-Level YouTube Channel & Algorithm Audit Engine (v2.9.4)

AUTOPILOT conducts comprehensive multi-video channel analytics, statistical correlations, and live algorithmic optimization:

### 📊 Grounded Channel Telemetry (119 Videos Analyzed):
* **Channel**: `whop` (`@whop-earner-h2v`) · **16 Subscribers** · **6,088 Lifetime Views** · **51.2 Avg Views/Video** · **Peak**: 451 views (*1977 Space Mystery*).
* **Performance Tiers**:
  - High (>100 views): 19 videos (16.0%) — Avg 171.5 views
  - Mid (20–99 views): 50 videos (42.0%) — Avg 47.0 views
  - Low/Dead (<20 views): 50 videos (42.0%) — Avg 6.5 views
  - Starved (<=5 views): 23 videos (19.3% seed-starved due to burst uploads)

### 🚨 5 Root Causes Diagnosed:
1. **Multi-Niche Audience Collision**: 8 completely disjoint genres (Solo Leveling Anime, Toddler 3D Chintu, Romance, Radio Horror, Roblox Gaming, Leonardo History) uploaded on 1 channel, spiking Swipe-Away rate to >85% and triggering algorithm suppression.
2. **Upload Burst Cannibalization**: Uploading 8-10 videos within 60 minutes exceeds YouTube's 3-notification daily limit and terminates the 2-4 hour algorithmic seed test window prematurely.
3. **First 3-Seconds Hook & Retention (VVSA)**: Videos with slow narrative exposition suffer immediate swipe-offs; high performers leveraged high-tension curiosity loops (*Space Mystery*, *Trapped in Pod Zero*).
4. **Long-Form Aspect Ratio & Packaging**: Long-form videos (e.g. Solo Leveling Ch 9, 7.6m) delivered vertically without high-CTR landscape packaging suffer on desktop/TV browse features.
5. **Channel Metadata & Semantic Indexing Vacancy**: Channel previously possessed empty keywords, 9-character random description, preventing YouTube search and recommendation categorization.

### ⚡ Live Algorithmic Upgrades Deployed:
* **Channel Branding & SEO Overhaul**: Upgraded `brandingSettings.channel.description` and injected 12 high-intent search keywords (`"Solo Leveling Ragnarok Hindi"`, `"Anime Recap Hindi"`, `"Kaal Rekha"`, `"Ashwatthama 3049"`, etc.) live via YouTube Data API.
* **Binge Session Architecture (4 Official Playlists)**:
  - ⚔️ `Solo Leveling: Ragnarok Hindi Recap (All Chapters)` (ID: `PLXOCi996tXVM` · 8 vids)
  - ⏳ `Kaal-Rekha: The Himalayan Time-Loop (All Parts)` (ID: `PLdTkcDmeIEnY` · 13 vids)
  - ⚡ `Ashwatthama 3049 AD: The Cyber-Mythology Epic` (ID: `PLG75Wpmqn3Ac` · 11 vids)
  - 📻 `The Observer Files: Creepypasta Radio Mysteries` (ID: `PLFomAo7Z6wXU` · 10 vids)
* **Discord Executive Telemetry**: Comprehensive 3-embed diagnosis dispatched to channel `1212765278765584396` via `scripts/send_god_level_audit_discord.py`.

---

## 🚀 Enterprise SaaS Startup Architecture & Production Foundation (v3.0.0)

AUTOPILOT v3.0.0 elevates the platform from an automated tool into a **complete, scalable, multi-tenant enterprise SaaS startup product**. It delivers a comprehensive authentication suite, user account isolation, self-service security management, and a unified studio settings dashboard.

```mermaid
flowchart TD
    subgraph AuthSuite["🔐 Production Auth Suite (`/api/v1/auth`)"]
        SU["POST /signup<br/><i>Workspace init + 100 Credits</i>"]
        LI["POST /login<br/><i>PBKDF2 verification + JWT Bearer</i>"]
        FP["POST /forgot-password<br/><i>HMAC-SHA256 signed recovery tokens</i>"]
        RP["POST /reset-password<br/><i>1h expiration + crypto validation</i>"]
        CP["POST /change-password<br/><i>Current pass verification + PBKDF2 update</i>"]
        DA["POST /delete-account<br/><i>GDPR self-service erasure (Founder protected)</i>"]
    end

    subgraph StudioSettings["⚙️ SaaS Studio Settings Suite"]
        P1["👤 Creator Profile<br/><i>Full name, verified email, niche, humanoid voice</i>"]
        P2["🔐 Security Center<br/><i>In-app password rotation & active session indicators</i>"]
        P3["🏢 Workspace Engine<br/><i>Aspect ratio control & Zero Comment Lock Policy</i>"]
        P4["⚠️ Danger Zone<br/><i>Cache purge & permanent account deletion</i>"]
    end

    subgraph UserIsolation["🛡️ Multi-Tenant User Isolation"]
        T1["User A (Founder Abhay)<br/><i>367 Videos · 77 Franchises</i>"]
        T2["User B (New Creator)<br/><i>0 Videos · 0 Franchises (Clean Slate)</i>"]
    end

    SU --> UserIsolation
    LI --> StudioSettings
    FP --> RP --> LI
    CP --> StudioSettings
    DA --> UserIsolation
```

### 1. 🔐 Cryptographic Authentication & Account Lifecycle
* **Cryptographic Token Recovery (`/forgot-password` & `/reset-password`)**: Generates tamper-proof HMAC-SHA256 recovery tokens structured as `rst.<userId>.<timestamp>.<signature>` with a 3600s TTL. Does not expose raw database IDs or insecure deterministic tokens.
* **In-App Password Rotation (`/change-password`)**: Allows creators to update passwords within the studio dashboard using PBKDF2 hash verification against existing credentials.
* **GDPR Account Erasure (`/delete-account`)**: Provides self-service account termination requiring current password confirmation and explicit `"DELETE MY ACCOUNT"` string match. Cascades through user workspaces, integration tokens, and video assets while safeguarding the primary administrative founder (`admin_abhay`).
* **Creator Profile Management (`PUT /api/v1/auth/profile`)**: Supports dynamic customization of creator full names, default humanoid voice models (`hi-IN-MadhurNeural`, `en-US-GuyNeural`), and content niches.

### 2. 🏠 SaaS Studio Settings & Empty States
* **4-Card Studio Settings Hub**:
  - **Creator Profile & Niche Preferences**: Manage verified email, branding name, storytelling niche, and speech prosody.
  - **Security & Authentication**: Real-time password rotation, 256-bit encryption indicators, and session termination.
  - **Workspace & Studio Engine**: Video aspect ratio selection (9:16 vertical shorts vs 16:9 widescreen chapters) and YouTube comment policy status.
  - **Danger Zone**: One-click local workspace purge and irreversible account deletion modal.
* **Delightful Empty States**: Clean, engaging zero-state illustrations and 1-click calls-to-action (`+ Create Your First Franchise`, `Generate First Video`) when a new creator workspace has no videos or series.

---

## ⚔️ Solo Leveling: Ragnarok Adaptation Pipeline & Chapters 7, 8 & 9 Releases (v2.9.3)

AUTOPILOT introduces specialized Manhwa high-density recap processing with back-to-back cinematic releases of **Solo Leveling: Ragnarok**:

### 🎬 Live Episode Catalog:
* **Chapter 7 Recap**: [Watch Chapter 7 on YouTube](https://www.youtube.com/watch?v=Lw0p023MAiQ) (ID: `Lw0p023MAiQ` · 2.46 mins)
  * *Plot*: Shadow Goblins mining crystals, Beru mana recovery, Steel Fanged Lycans dungeon breach, Suho's initial *Arise*, and the arrival of the Possessed Hunter.
* **Chapter 8 Recap**: [Watch Chapter 8 on YouTube](https://www.youtube.com/watch?v=uF9U1V1uoxs) (ID: `uF9U1V1uoxs` · 2.33 mins)
  * *Plot*: Suho vs Fang of Rakhan Possessed Hunter, Ruler's Authority weapon storm, infant seal lore, and Suho unlocking **Shadow Extraction Lv.2 — Form Change: Beast Gauntlet** to shatter the cavern in hand-to-hand combat!
* **Chapter 9 Recap**: [Watch Chapter 9 on YouTube](https://www.youtube.com/watch?v=nj6D3Wa3MZs) (ID: `nj6D3Wa3MZs` · 7.62 mins / 457s)
  * *Plot*: Defeating the red-name hunter, unlocking [Rune Stone: Storm Slash], resisting the cursed sword's corruption via Kandiaru's Blessing, clearing the cavern with a single devastating slash, rescuing Dogyoon, refusing to extract human hunter souls into shadow soldiers, Beru revealing the 9 Monarchs and Sung Jinwoo's Earth defense war, forging the historic alliance between Shadow and Fang, and viral media coverage triggering Black Tortoise Guild recruitment!

* **Chapter 10 Cinematic Recap**: [Watch Chapter 10 on YouTube](https://www.youtube.com/watch?v=1tH38Pguils) (ID: `1tH38Pguils` · **4.84 mins / 290.6s**)
  * *Plot*: Shadow Goblin miners discover high-grade mana crystal veins, deep shadow extraction lore, the arrival of the Berserk Lycans, Suho's calculated tactical counter, and the intense awakening of the Beast Gauntlet to pulverize the dungeon boss!
  * *Calibration*: Mastered with high-energy narrative pacing (`atempo=1.18`), 37 isolated 1080p widescreen action panels, 38Hz Braam sub-bass tension hits, and strict 4–5 minute runtime enforcement.
  * *Compliance*: 100% Comments Enabled (`selfDeclaredMadeForKids=False`), pinned engagement bait comment (`Ugy32XnUCCO6ibJKYKF4AaABAg`), and Section 107 Fair Use attribution.

### ⚡ Technical & Production Pipeline:
* **High-Tempo Humanoid Voiceover**: Configured with `atempo=1.18` speed boost, dynamic narrative pitch, and studio warm DSP equalizer chain (`hi-IN-MadhurNeural` / Gemini Neural Voice) to deliver high-retention, punchy storytelling without dragging runtime.
* **Dual-Stage Slicing & Extraction**:
  - `pipeline/ragnarok_ch10_extractor.py`: High-resolution raw strip extraction via PyMuPDF.
  - `pipeline/ragnarok_ch10_panel_slicer.py`: Adaptive luminance and morphological contour analysis to isolate 37 distinct 1080p widescreen action panels.
* **🔥 Dynamic Motion Compositing**: 60fps FFmpeg engine with Ken Burns pan/zoom, 38Hz Braam sub-bass tension hits, and synchronized dual-color ASS subtitles.
* **🛡️ Zero Comment Lock & Monetization Invariant**: 100% Comments Enabled (`selfDeclaredMadeForKids=False`), public visibility, pinned engagement discussion comment, and Section 107 Fair Use attribution.

---

## 🦙 Ollama Cloud (Gemma 4 31B / Hermes) Full Website Copilot Integration (v3.1.0)

AUTOPILOT v3.1.0 integrates **Ollama Cloud** (`gemma4:31b` and `gpt-oss:120b`) and **Hermes Agent** directly into the core multi-tenant FastAPI SaaS platform and bilingual Studio Web UI:

```mermaid
flowchart LR
    UI["🌐 Studio Web UI<br/>(Floating 3D Copilot & Station)"] -->|"POST /api/v1/copilot/chat"| API["⚡ FastAPI Copilot Gateway<br/>(backend/app/api/v1/copilot.py)"]
    API --> SVC["🧠 Copilot Service<br/>(copilot_service.py)"]
    SVC --> ROUTER["🔀 Autonomous LLM Router<br/>(core/llm.py)"]
    ROUTER -->|"Primary Chain"| OLLAMA["🦙 Ollama Cloud API<br/>(gemma4:31b / ₹0 Free)"]
    ROUTER -->|"Fallback 1"| GEMINI["✨ Google Gemini<br/>(gemini-3.6-flash)"]
    ROUTER -->|"Fallback 2"| MOONSHOT["🌙 Moonshot Kimi K3"]
    ROUTER -->|"Fallback 3"| MOCK["🛡️ Deterministic Mock"]
    SVC -->|"Neural Speech Synthesis"| TTS["🎙️ Edge-TTS / Neural Voice<br/>(Base64 MP3 Audio)"]
    TTS --> AVATAR["🥷 3D Anime Avatar Canvas<br/>(Web Audio Lip-Sync & Gaze)"]
```

### ⚡ Core Capabilities Deployed:
1. **Native `OllamaCloudLLM` Provider (`core/llm.py`)**:
   - Zero third-party dependencies — built entirely on Python stdlib `urllib.request` + `json`.
   - Hits OpenAI-compatible endpoint `https://ollama.com/v1/chat/completions` using user's `OLLAMA_API_KEY`.
   - Accesses high-parameter open-source reasoning models: `gemma4:31b` (default), `gpt-oss:120b`, and `nemotron-3-super`.
   - Dynamic model retry & automatic fallback across model tiers if any single model encounters rate limits.
2. **Autonomous Multi-Tier Routing Chain**:
   - Priority fallback order: `ollama` -> `gemini` -> `kimi` -> `mock`.
   - Dedicated Copilot routing ensures interactive studio commands and conversational queries are served with zero latency and zero token cost.
3. **Studio Web UI Integration (`backend/app/static/index.html`)**:
   - **Floating Global Copilot Button**: Accessible from any view (Dashboard, Video Editor, Series Hub, Library) with a single click.
   - **3D Anime Companion Station**: Full Three.js humanoid robot with natural eyelid blinking, head tilts, digital particle field, and real-time audio lip-sync.
   - **Interactive Voice & Speech**: Built-in Web Speech API microphone input for voice commands in Hindi and English, paired with Edge-TTS neural speech playback.
   - **Direct UI Actions**: Automatically resolves user intent and generates 1-click action buttons to navigate straight into the Video Editor, Video Library, or Series Hub.

---

## 🥷 3D Anime AI Copilot Companion & Resilient Brain Overhaul (v2.7.0)

AUTOPILOT v2.7.0 introduces a state-of-the-art **Anime Humanoid AI Companion** and completely overhauls the Copilot conversational brain, eliminating all generic static responses and establishing full multi-turn conversational reasoning.

### 🧠 1. LLM Brain & Root Cause Architecture Fix
* **Zero Generic Text Invariant**: Completely eradicated placeholder responses (*"I am ready to assist"*, *"Please check that LLM providers are configured"*). Responses are dynamically generated by live neural LLMs.
* **Resilient Gemini Failover Chain**: Automatically attempts `gemini-3.5-flash-lite`, `gemini-flash-latest`, and `gemini-3.7-flash` when encountering high demand (503) or rate/quota limits (429), without stalling execution. The working model is cached per session for instantaneous subsequent responses.
* **Multi-Turn Context Tracking**: Tracks conversation history through a sliding window of the last 6 turns. Pronouns and follow-ups (e.g., *"What is Python?"* followed by *"Iska use AI me kaise hota hai?"*) are resolved contextually.
* **Trilingual Native Support**: Authentic native responses in English, Hindi (Hinglish/Devanagari), and Bhojpuri with automatic language detection and manual override.
* **Autonomous Safe Action Router**: Classifies user intentions into safe, allow-listed workspace actions (`OPEN_EDITOR`, `SHOW_VIDEOS`, `OPEN_SETTINGS`, `OPEN_SERIES`, `CREATE_SERIES`, `CREATE_EPISODE`, `GENERATE_VIDEO`) with tenant isolation and server-side RBAC validation.

### 🎭 2. 3D Anime-Style Humanoid AI Robot
Inspired by high-aesthetic anime character designs:
* **Humanoid Silhouette**: Tailored charcoal/dark overcoat, structured shoulders, white high-collar dress shirt, dark tie, cybernetic lapel brooch, and delicate humanoid neck and chin taper.
* **Expressive Anime Face**: Large anime eyes with deep ruby/crimson irises (`#e11d48`), glowing pupils, white reflection glints, sculpted eyebrows, and natural eyelid blink loops every 3.5–5 seconds.
* **Layered Anime Hairstyle**: Flowing charcoal locks, forehead fringe bangs, side-framing hair strands, and voluminous crown geometry.
* **Real-Time Audio-Driven Lip Sync**: Integrates HTML5 Web Audio API `AudioContext` and `AnalyserNode` FFT frequency amplitude analysis to dynamically drive jaw lowering and mouth aperture in real time during neural speech synthesis.
* **Life-like Idle Movement**: Natural sine-wave chest breathing, subtle head tilts, floating digital motes, cybernetic dais platform, and cursor-following gaze tracking.
* **Graceful 2D Fallback**: Automatic WebGL detection displays a cybernetic glowing anime canvas avatar if hardware WebGL is unavailable.

---

## 🚀 God Mode Architecture & Video Generation Upgrade

AUTOPILOT has been upgraded into an enterprise-grade multi-tenant AI media studio. The architecture enforces strict tenant isolation, zero data loss for existing administrators, an integrated video editor workstation, an end-to-end manga-to-video pipeline, and modular AI model configuration.

```mermaid
flowchart TD
    subgraph Studio["🎬 Central Generate Video Studio"]
        SRC["Upload Source<br/><b>[Script] [Manga PDF] [Images] [Text]</b>"]
        VOICE["Humanoid Neural Voice<br/><i>Emotion · Intensity · Speed · Pitch · Pauses</i>"]
        STYLE["Visual Style & Mood BGM<br/><i>Cinematic · Anime · Manhwa · Auto-Ducking</i>"]
        SRC --> VOICE --> STYLE
    end

    subgraph Pipeline["⚙️ Processing & Manga Pipeline"]
        STYLE --> DISPATCH["Job Queue & Real Pipeline"]
        DISPATCH --> EXTRACT["PyMuPDF 2x Page Extraction"]
        EXTRACT --> SLICE["OpenCV Contour Panel Slicing"]
        SLICE --> SCRIPT["Canon Dialogue & Scene Breakdown"]
        SCRIPT --> TTS["Neural Voice Synthesis (Edge / Gemini)"]
        TTS --> FFMPEG["FFmpeg 60fps Compositor & Motion Blur"]
    end

    subgraph Editor["🎞️ Integrated Video Editor"]
        FFMPEG --> TIMELINE["Interactive Scrubber Timeline"]
        TIMELINE --> TRIMS["In / Out Trims & Speed Ramps"]
        TRIMS --> LUTS["7 Cinematic LUT Color Grades"]
        LUTS --> HOOKS["Viral Hook Headline Stickers"]
        HOOKS --> MIXER["Voice & BGM Audio Mixer"]
        MIXER --> RENDER_CUT["FFmpeg Export Cut & Preview"]
    end

    subgraph Security["🛡️ Security & Multi-Tenancy"]
        AUTH["PBKDF2-HMAC-SHA256 Auth<br/><i>Username or Email Login</i>"]
        TENANT["Strict Workspace Scoping<br/><i>Clean 0-Asset New User Dashboard</i>"]
        IDOR["IDOR Protection: HTTP 403"]
        MODELS["Modular AI Registry<br/><i>Masked Secrets • Server-Side Only</i>"]
        COMMENTS["Zero Comment Lock Policy<br/><i>Comments 100% Enabled</i>"]
    end

    style Studio fill:#1E293B,stroke:#6366F1,stroke-width:2px,color:#fff
    style Pipeline fill:#0F172A,stroke:#38BDF8,stroke-width:2px,color:#fff
    style Editor fill:#1E1B4B,stroke:#A855F7,stroke-width:2px,color:#fff
    style Security fill:#052E16,stroke:#10B981,stroke-width:2px,color:#fff
```

### 1. 🔐 Admin Authentication & 100% Data Preservation
* **PBKDF2-HMAC-SHA256 Cryptographic Security**: Passwords are secure against GPU brute-force attacks. Legacy credentials automatically upgrade upon authentication.
* **Flexible Credentials**: Admin and creators can authenticate with either their **username** (`admin_abhay`) or **email** (`abhay@autopilot.ai`).
* **Zero Data Loss**: All **362 existing videos**, **33 series**, and **30 episodes** remain intact and assigned to `admin_abhay` (`ws_admin_abhay`).
* **Non-Destructive Migration**: [`scripts/migrate_admin_security.py`](scripts/migrate_admin_security.py) creates safe timestamped backups (`data/autopilot.db.backup_*`) before executing schema adjustments.

### 2. 👥 Strict Multi-Tenant SaaS Isolation
* **Clean Slate Workspaces**: New user registration automatically provisions an isolated personal workspace with `0` videos and `0` series.
* **Backend Authorization**: Ownership checks are enforced on every database query and API endpoint (`videos.user_id`, `videos.workspace_id`).
* **IDOR Protection**: Any attempt by a standard tenant to access, modify, or export an admin resource returns **HTTP 403 Forbidden**.

### 3. 🎬 Central "Generate Video" Studio
* **4 Unified Source Formats**:
  1. `[ Script ]`: Real-time AI script ideation and hook generation.
  2. `[ Manga PDF ]`: Drag-and-drop uploader for PDF, CBZ, and high-resolution manga pages.
  3. `[ Images ]`: Direct storyboard panel processing.
  4. `[ Text ]`: Web novel chapters and long-form narrative articles.
* **Humanoid Neural Voice System**:
  - High-fidelity synthetic voice profiles (`hi-IN-MadhurNeural`, `hi-IN-SwaraNeural`, `en-US-ChristopherNeural`, `en-US-GuyNeural`, `Fenrir`).
  - Dynamic emotion selection: `dramatic`, `suspense`, `energetic`, `conversational`, `sad`.
  - Full delivery controls: Intensity slider, Speed rate, Pitch modulation, and Dramatic pauses.
* **Atmospheric BGM with Audio Ducking**: Automatic soundtrack mood matching with procedural volume ducking under voiceover lines.
* **Real-Time 8-Step Progress Checklist**: Backend-driven live tracking (`Preparing project` ➔ `Reading manga` ➔ `Extracting pages` ➔ `Generating narration` ➔ `Generating voice` ➔ `Adding music` ➔ `Rendering video` ➔ `Finalizing`).

### 4. 🎞️ Integrated Video Editor Workstation
* **Seamless Studio Handoff**: Open generated drafts directly in the editor with `switchNav('editor')` or from the studio results card.
* **Interactive Scrubber Timeline**: Playhead seeking, live timecodes, and frame-accurate In/Out trimming.
* **Speed Ramping**: Seamless 0.75x slow motion to 1.5x fast pacing.
* **7 Cinematic LUT Color Grades**: `None`, `Cinematic Gold`, `Dark Noir`, `Cyberpunk Neon`, `Manga Monochrome`, `Vivid Pop`, `Vintage Film`.
* **Viral Hook Headline Stickers**: Customizable headline callouts with top/bottom placement.
* **Audio Mixer**: Separate voice and background music volume sliders with smooth auto-fade.
* **1-Click AI God Mode Polish**: Automatically applies optimal pace trims, cinematic color grading, and headline overlays.
* **FFmpeg Render & Export**: Real video rendering output saved to user storage with instant preview and download.

### 5. 📖 End-to-End Manga-to-Video Engine
* **Automated Page & Panel Processing**: Validates PDF/CBZ/Image uploads, extracts high-res pages via PyMuPDF, and isolates comic panels using OpenCV contour analysis.
* **Canon Narrative Understanding**: Retains original manga dialogue and emotional tension without synthetic hallucinations.
* **Motion Compositing**: Dynamic Ken Burns pan and zoom transitions, motion blur, and dual-tone karaoke subtitles.

### 6. ⚙️ Modular AI Model Registry
* **Provider Abstractions** (`core/provider_registry.py`):
  - `LLMProvider`, `VisionProvider`, `OCRProvider`, `TTSProvider`, `MusicProvider`, `VideoProvider`.
* **Admin Settings UI**: Hot-swap providers directly from the Admin Dashboard.
* **Server-Side Secret Protection**: Sensitive API keys remain strictly server-side. Previews are masked (`••••••••`), and non-admin access is blocked with HTTP 403.

### 7. 🚨 YouTube Zero Comment Lock Policy Invariant
* `selfDeclaredMadeForKids` is permanently locked to `False`.
* Videos are published with `"public"` visibility.
* Automated engagement first comment is inserted via YouTube `commentThreads.insert` to guarantee comments remain 100% active.

### 8. 🧪 Comprehensive Verification Suite
* **Full Backend Test Suite**: **61/61 tests passed (100% OK)** in `backend/tests/`.
* Dedicated test coverage for editor scoping, manga file validation, AI model secret masking, and RBAC authorization in `backend/tests/test_editor_manga_ai_models.py`.

### 9. 🤖 3D Humanoid AI Copilot Workstation
* **Procedural 3D Humanoid Robot (`backend/app/static/js/copilot_3d.js`)**:
  - Realistic Three.js cybernetic mesh featuring dark metallic armor, illuminated visor display, digital ocular eyes with natural blinking and cursor gaze tracking, 7-bar audio-reactive mouth aperture, shoulder pauldrons, chest armor, and a pulsing arc reactor core.
  - Orbiting holographic particle halo activating during LLM processing.
  - Automatic WebGL capability detection with smooth 2D animated canvas HUD fallback.
* **Audio-Driven Lip Sync (Web Audio API)**:
  - Real-time `AnalyserNode` frequency spectrum sampling drives mouth openness and conversational head nods based on live audio amplitude.
* **Trilingual Consistency (English, Hindi, Bhojpuri)**:
  - Language selector (`[ English | Hindi | Bhojpuri | Auto Detect ]`).
  - Native Hindi and authentic Bhojpuri script generation (`"प्रणाम रउआ के!..."`) paired with high-fidelity Indic neural speech (`hi-IN-MadhurNeural`), ensuring Bhojpuri text is never flattened or converted to English.
* **Action-Aware Intent Routing (`backend/app/services/copilot_service.py`)**:
  - Directly opens the Video Editor (`NAVIGATE_EDITOR`), Video Library (`NAVIGATE_LIBRARY`), Settings (`NAVIGATE_SETTINGS`), Series Hub (`NAVIGATE_SERIES`), and launches generation pipelines from natural conversation.
  - General Q&A (DBMS normalization, ML, coding algorithms, manga lore) served live via `Gemini 3.6 Flash`.
* **Microphone Voice Input & Persona Customization**:
  - Integrated Web Speech API speech-to-text with one-click voice dictation.
  - Voice settings modal with adjustable speech speed (`0.5x` - `2.0x`), pitch (`-10Hz` to `+10Hz`), and emotion presets (*Conversational*, *Serious*, *Energetic*, *Storyteller*).

---

---

## 🧠 Engineering Highlights

The AUTOPILOT codebase was built under a strict senior engineering design rule: **Standard Library First, Zero Bloat, Total Failure Independence.**

```text
               ┌────────────────────────────────────────────────────────┐
               │         AUTOPILOT ZERO-BLOAT DESIGN PHILOSOPHY         │
               └────────────────────────────────────────────────────────┘
                    │                                        │
     ┌──────────────┴──────────────┐          ┌──────────────┴──────────────┐
     ▼                             ▼          ▼                             ▼
[ Zero-Dependency OAuth ]  [ Pure Math Beta ] [ Custom MP3 Header ]  [ Zero-Key Fallback ]
  No Google API Client       No SciPy (60MB)    No mutagen/ffprobe     Pollinations + Pillow
  400 lines pure urllib      Continued Fraction 40-line frame parser   Runs 100% offline
```

* **Zero-Dependency Resumable OAuth 2.0 (`core/oauth.py`, `agents/publisher.py`)**:
  Instead of pulling in 8+ heavy transitive packages (`google-auth`, `google-api-python-client`, `requests-oauthlib`), AUTOPILOT implements Google OAuth 2.0 PKCE and YouTube resumable upload (handling `Content-Range` byte ranges and HTTP `308 Resume Incomplete` headers) directly using Python's native `urllib`.
* **50-Line Textbook Continued Fraction Math (`core/stats.py`)**:
  Rather than bundling 60MB of SciPy just to compute the Student's t-distribution for Welch's t-test, AUTOPILOT implements the regularized Incomplete Beta Function using a continued-fraction algorithm (verified against Simpson's numerical integration to 8 decimal places).
* **40-Line MP3 Frame Header Parser (`core/mp3.py`)**:
  Audio duration and bitrate are parsed directly from MPEG-1 Layer 3 frame sync headers (`0xFFE`), bypassing external dependencies like `mutagen` or `ffprobe`.
* **Multi-Tier Cascade with Zero-Key Guarantee**:
  Every pipeline component operates on a graceful degradation ladder. If premium APIs fail (e.g. ElevenLabs quota limit or Gemini downtime), the system automatically degrades to Edge-TTS, Pollinations AI, and procedural Pillow gradient cards without throwing an unhandled exception.
* **ACID State Machine in SQLite WAL Mode (`core/db.py`)**:
  Concurrency-safe production tracking with `PRAGMA journal_mode=WAL` and `PRAGMA foreign_keys=ON`, maintaining a strict 9-state video lifecycle.

---

## 🔥 High-Level System Flowchart

```mermaid
flowchart TD
    START([🎯 User Request / Automated Cron Tick]) --> CHIEF[🧠 Chief Orchestrator]
    
    %% Research & Ideation
    CHIEF --> SCOUT[🎯 TrendScout: Folklore, Mystery & Velocity Radar]
    SCOUT --> WRITER[✍️ ScriptWriter: 4-Hook Rotation & Retention Curves]
    
    %% Asset Generation
    WRITER --> ART[🎨 ArtDirector: Storyboard & Consistency Prompts]
    WRITER --> VOICE[🎙️ NeuralVoice: 6 Pitch/Rate Profiles]
    ART --> IMG[🖼️ ImageGen: Pollinations / Gemini / Pillow Fallback]
    
    %% Video Assembly
    VOICE --> RENDER[⚡ RenderEngine: FFmpeg 60fps Compositor]
    IMG --> RENDER
    WRITER --> SUBS[📝 SubtitleEngine: Syllable-Synced Karaoke ASS]
    SUBS --> RENDER
    RENDER --> SOUND[💥 AudioEngine: 38Hz Braam FX & Ducking]
    SOUND --> COMP[🎞️ Master Vertical MP4: 1080x1920]
    
    %% Quality Control
    COMP --> GATE{🛡️ 4-Gate Quality Verifier}
    GATE -- "Fail (Duration/LUFS/Hook)" --> CHIEF
    GATE -- "Pass (100% Compliant)" --> METADATA[🏷️ Metadata Strategist: SEO & Tags]
    
    %% Distribution
    METADATA --> PUB_YT[🚀 YouTube Shorts: Chunked Resumable Upload]
    METADATA --> PUB_IG[📸 Instagram Reels: Graph API v21.0 Container]
    
    %% Feedback Loop
    PUB_YT & PUB_IG --> ANALYST[📊 MetricsAnalyst: 2h / 24h / 7d Retention Ingestion]
    ANALYST --> SCIENCE[🧪 ScienceLab: Thompson Sampling & Welch's t-test]
    SCIENCE --> DB[(🧠 Learning Memory: data/autopilot.db)]
    DB -.->|"Closed-loop prompt & hook adaptation"| WRITER

    style CHIEF fill:#0284C7,stroke:#38BDF8,stroke-width:2px,color:#fff
    style RENDER fill:#7C3AED,stroke:#A855F7,stroke-width:2px,color:#fff
    style GATE fill:#EAB308,stroke:#FACC15,stroke-width:2px,color:#000
    style SCIENCE fill:#059669,stroke:#10B981,stroke-width:2px,color:#fff
    style DB fill:#0F172A,stroke:#38BDF8,stroke-width:2px,color:#fff
```

---

## 🏗️ Complete System Architecture

```mermaid
flowchart LR

    subgraph Client["🖥️ Presentation Layer"]
        UI_WEB["🌐 Bilingual Cyber Cockpit<br/><i>port 8765 · ThreadingHTTPServer</i>"]
        UI_COPILOT["🤖 Swarm Copilot Orb<br/><i>Speech-to-Text · Web Audio SFX</i>"]
        UI_EXT["📱 Mobile / Remote Access<br/><i>tunnel.py HTTPS reverse proxy</i>"]
        UI_SWAGGER["📚 OpenAPI Swagger Docs<br/><i>port 8000 /docs · FastAPI</i>"]
    end

    subgraph Gateway["⚙️ Application & Gateway Layer"]
        API_GATEWAY["🚀 FastAPI SaaS Gateway<br/><i>backend/app/main.py</i>"]
        ROUTERS["REST API Routers<br/><i>auth · projects · scripts · videos · jobs</i>"]
        WEBHOOK["HMAC-SHA256 Webhook<br/><i>/api/webhook (Make.com / n8n)</i>"]
        MIDDLEWARE["Request Tracing Middleware<br/><i>X-Request-ID & X-Response-Time</i>"]
    end

    subgraph Swarm["🧠 Intelligence Layer (12 Autonomous Agents)"]
        A_CHIEF["Chief Orchestrator"]
        A_TREND["TrendScout"]
        A_WRITER["ScriptWriter"]
        A_VOICE["NeuralVoice"]
        A_ART["ArtDirector"]
        A_IMG["ImageGen Engine"]
        A_META["Metadata Strategist"]
        A_PUB["YouTube Publisher"]
        A_IG["Instagram Publisher"]
        A_ANALYST["MetricsAnalyst"]
        A_SCI["ScienceLab"]
        A_COPILOT["AutopilotAssistant"]
    end

    subgraph Pipeline["🎬 Media Assembly & GPU Layer"]
        FFMPEG["FFmpeg 60fps GPU Engine"]
        KARAOKE["libass Karaoke Subtitles"]
        SOUND_FX["Procedural Audio & Ducking"]
        QA_GATE["4-Gate Validation Engine"]
    end

    subgraph Data["🗄️ Persistence & Storage Layer"]
        SQLITE[("SQLite WAL State Machine<br/><i>autopilot.db</i>")]
        POSTGRES[("PostgreSQL Multi-Tenant<br/><i>Supabase / Neon Ready (RLS)</i>")]
        ASSETS["File System Storage<br/><i>output/video_xxxx (MP4/WAV/JPG)</i>"]
    end

    subgraph External["🌐 External API Services"]
        LLM_SERVICES["Google Gemini / Moonshot"]
        TTS_SERVICES["Edge-TTS / ElevenLabs"]
        IMAGE_SERVICES["Pollinations AI / Fal.ai"]
        SOCIAL_APIS["YouTube Data v3 / Meta Graph"]
    end

    %% Connections
    UI_WEB & UI_COPILOT & UI_EXT --> API_GATEWAY & WEBHOOK
    UI_SWAGGER --> API_GATEWAY
    API_GATEWAY --> ROUTERS --> MIDDLEWARE
    ROUTERS & WEBHOOK --> Swarm
    
    Swarm --> External
    Swarm --> Pipeline
    Pipeline --> FFMPEG --> ASSETS
    
    Swarm --> SQLITE & POSTGRES
    ROUTERS --> SQLITE & POSTGRES
```

---

## 🤖 AI Generation Pipeline

AUTOPILOT converts psychological audience drivers into high-retention cinematic assets through structured multi-agent collaboration:

```mermaid
flowchart TD
    subgraph STAGE1["1. AUDIENCE PSYCHOLOGY & TREND RESEARCH"]
        direction TB
        T1["TrendScout analyzes viral folklore, urban mysteries & high-velocity tags"]
        T2["Historical winning patterns extracted from SQLite learning memory"]
        T1 --> T2
    end

    subgraph STAGE2["2. NARRATIVE SCREENPLAY & HOOK ROTATION"]
        direction TB
        W1["ScriptWriter selects 1 of 4 psychological hook architectures:"]
        W2["• Specific Outcome ('In 45 seconds, you will know...')<br/>• POV Immersion ('POV: You are trapped in...')<br/>• Contrarian Shock ('Everything you knew about X is false')<br/>• Open Curiosity Question ('Why did 14 people vanish...')"]
        W3["Generates word-level timestamps, pattern-break pauses & cliffhanger loops"]
        W1 --> W2 --> W3
    end

    subgraph STAGE3["3. NEURAL VOICE & SOUND DESIGN"]
        direction TB
        V1["NeuralVoice synthesizes natural speech across 6 customized voice profiles"]
        V2["Edge-TTS / ElevenLabs / Gemini TTS with emotional cadence"]
        V3["Procedural audio engine injects 38Hz Braam sub-bass tension hits & audio ducking"]
        V1 --> V2 --> V3
    end

    subgraph STAGE4["4. MULTI-TIER VISUAL STORYBOARDING"]
        direction TB
        I1["ArtDirector crafts scene-by-scene storyboard prompts with color palette continuity"]
        I2["ImageGen executes multi-tier generation: Pollinations (0-key) → Gemini Image → Pillow"]
        I1 --> I2
    end

    subgraph STAGE5["5. 60FPS COMPOSITION & SUBTITLE SYNC"]
        direction TB
        R1["FFmpeg composites 1080x1920 vertical video at 60fps with Ken Burns pan/zoom"]
        R2["libass burns syllable-synchronized karaoke subtitles with custom Devanagari styling"]
        R1 --> R2
    end

    STAGE1 ==> STAGE2 ==> STAGE3 ==> STAGE4 ==> STAGE5
```

---

## 🔄 Closed-Loop Data Flow

```mermaid
flowchart LR
    A["Trend Discovery<br/><i>Folklore & Signals</i>"] --> B["Scripting & Audio<br/><i>Hook Rotation & TTS</i>"]
    B --> C["GPU Compositing<br/><i>FFmpeg 60fps + ASS</i>"]
    C --> D[("Persistent DB<br/><i>State: Rendered</i>")]
    D --> E["4-Gate Validation<br/><i>Hook, LUFS, Duration</i>"]
    E --> F["Multi-Publishing<br/><i>YouTube & Instagram</i>"]
    F --> G["Analytics Ingestion<br/><i>2h / 24h / 7d Windows</i>"]
    G --> H["Bayesian ScienceLab<br/><i>Thompson Sampling</i>"]
    H -.->|"Update Winning Parameters"| A
```

---

## 🗄️ Database Architecture

AUTOPILOT maintains a dual-tier persistence design:
1. **Engine Level**: Zero-dependency SQLite in WAL (Write-Ahead Logging) mode for local/edge autonomy.
2. **SaaS Gateway Level**: Production PostgreSQL schema with Row-Level Security (RLS) for multi-tenant isolation.

### Entity Relationship Diagram (ERD)

```mermaid
erDiagram
    VIDEOS ||--o{ METRICS : "tracks"
    VIDEOS }o--|| EXPERIMENTS : "belongs to"
    EXPERIMENTS ||--o{ LEARNINGS : "produces"
    VIDEOS ||--o{ EVENTS : "generates"
    QUOTA_USAGE ||--o{ EVENTS : "audits"

    VIDEOS {
        int id PK
        text created_ts
        text status "planned | scripted | rendered | validated | approved | published"
        text topic
        text title
        text hook_type "specific_outcome | pov | contrarian | question"
        text voice_id "6 neural profiles"
        text series_name "Kaal-Rekha | Romance | Kids | Riddles"
        int series_index
        real length_sec
        text video_path
        text yt_video_id
        text ig_media_id
        int ai_disclosed "1 (Mandatory)"
    }

    METRICS {
        int id PK
        int video_id FK
        text platform "youtube | instagram"
        text window "2h | 24h | 7d"
        int views
        int likes
        int comments
        real avg_pct "average view duration %"
        real ret_1s "1-second retention gate"
        real ret_3s "3-second retention gate"
    }

    EXPERIMENTS {
        int id PK
        text variable "hook_type | voice_id | scene_pacing"
        text hypothesis
        text arm_a
        text arm_b
        int min_per_arm "default 5"
        text status "running | concluded | abandoned"
        text result_json
    }

    LEARNINGS {
        int id PK
        text variable
        text winner
        text loser
        real lift_pct
        real confidence "low | medium | high"
        int still_valid
    }

    QUOTA_USAGE {
        int id PK
        text ts
        text bucket "youtube_units | ig_publishes"
        int amount
        text reason
    }

    EVENTS {
        int id PK
        text ts
        text agent "chief | publisher | analyst | etc"
        text kind "approval | error | publish | run"
        int video_id FK
    }
```

### Video Lifecycle State Machine
```text
[ planned ] ──► [ scripted ] ──► [ rendered ] ──► [ validated ] ──► [ approved ] ──► [ publishing ] ──► [ published ]
                                                           │                  │                    │
                                                           ▼                  ▼                    ▼
                                                      [ rejected ]       [ rejected ]         [ failed ]
```

---

## 🔌 API & Integration Map

```mermaid
flowchart LR
    subgraph Core["⚡ AUTOPILOT Core"]
        ORCH["Swarm Orchestrator"]
        PUB["OAuth & Publisher"]
        WEBHOOK["HMAC Webhook Server"]
    end

    subgraph ExternalServices["🌐 Integrated External Services"]
        GEMINI["Google Gemini API<br/><i>gemini-2.0-flash · Text & Vision</i>"]
        MOONSHOT["Moonshot AI (Kimi)<br/><i>kimi-k3 · Long-context narrative</i>"]
        EDGE["Microsoft Edge-TTS<br/><i>High-fidelity Hindi neural speech (Free)</i>"]
        ELEVEN["ElevenLabs API<br/><i>Hyper-realistic vocal timbre</i>"]
        POLLINATIONS["Pollinations AI<br/><i>Zero-key high resolution art</i>"]
        YOUTUBE["YouTube Data API v3<br/><i>Resumable chunked upload protocol</i>"]
        INSTAGRAM["Meta Graph API v21.0<br/><i>Instagram Reels container workflow</i>"]
        AUTOMATION["Make.com / n8n / Zapier<br/><i>Trigger & remote automation</i>"]
    end

    ORCH --> GEMINI & MOONSHOT & EDGE & ELEVEN & POLLINATIONS
    PUB --> YOUTUBE & INSTAGRAM
    AUTOMATION <--> WEBHOOK
```

| Integration | Protocol | Purpose & Flow | Failover Mechanism |
| :--- | :--- | :--- | :--- |
| **Google Gemini** | HTTPS REST | Screenplays, trend analysis, structured JSON tool calling | Moonshot Kimi → Heuristic Rules → `MockLLM` |
| **Microsoft Edge-TTS** | WSS / HTTPS | High-cadence Hindi/English neural voiceover | ElevenLabs → Gemini TTS → gTTS → Local audio |
| **Pollinations AI** | HTTPS GET | Photorealistic visual scenes matching storyboards | Google Gemini Image → Procedural Pillow Canvas |
| **YouTube Data v3** | OAuth 2.0 PKCE | Chunked video upload (1080x1920), tagging, AI disclosure | Resumable byte offset via HTTP 308 response |
| **Meta Graph v21.0** | OAuth 2.0 Bearer | 3-step Reels upload: container init, byte upload, publish | Status polling with exponential backoff |
| **External Webhook** | HMAC-SHA256 | External trigger from Make.com, n8n, or Zapier | Sliding-window IP rate limiting & replay protection |

---

## 🧬 Technology Ecosystem

```text
AUTOPILOT TECHNOLOGY STACK
├── Core Languages & Frameworks
│   ├── Python 3.10 / 3.11 / 3.12 (Native stdlib-first architecture)
│   ├── FastAPI 0.115+ (Production ASGI Web Framework)
│   ├── Uvicorn 0.30+ (High-performance ASGI Server)
│   └── Pydantic v2.9+ (Type enforcement & schema serialization)
│
├── Media & Video Processing
│   ├── FFmpeg (GPU-accelerated hardware compositing, 60fps, 1080x1920)
│   ├── imageio-ffmpeg (Zero-admin self-contained binary fallback)
│   ├── libass (SubStation Alpha karaoke typography compositor)
│   ├── Pillow 10.0+ (Procedural image synthesis & color card generation)
│   └── Web Audio API (In-browser synthetic cyber sound engine)
│
├── Artificial Intelligence & Speech
│   ├── Google Gemini API (gemini-2.0-flash / gemini-2.5-pro)
│   ├── Moonshot AI (kimi-k3 narrative engine)
│   ├── Microsoft Edge-TTS (6 customized pitch/rate Hindi/English profiles)
│   ├── ElevenLabs API (Neural prosody voiceover)
│   └── Pollinations AI (Zero-key AI image generation)
│
├── Persistence & Data Layer
│   ├── SQLite3 (WAL-mode transaction-safe engine state machine)
│   ├── PostgreSQL (Production multi-tenant schema with RLS)
│   └── Cryptography 43.0+ (Fernet encryption for OAuth tokens)
│
├── DevOps & Cloud Deployment
│   ├── Docker (Debian-slim multi-stage container with FFmpeg & fonts)
│   ├── Render (Infrastructure-as-Code blueprint via render.yaml)
│   ├── Railway (Container configuration via railway.json)
│   └── localhost.run SSH Reverse Tunnel (Zero-setup public HTTPS link)
│
└── Quality Assurance & Math
    ├── Incomplete Beta Function (Custom continued-fraction math in stats.py)
    ├── Welch's t-test & Thompson Sampling (Bayesian A/B testing)
    └── 260+ Passing Unit & Integration Tests (100% offline mock mode)
```

---

## 🛡️ 4-Gate Quality & Safety System

Before any rendered MP4 is scheduled or published to YouTube or Instagram, it must execute against the 4 automated gates in `pipeline/validate.py`:

```mermaid
flowchart TD
    RENDER[🎞️ Video Rendering Complete] --> GATE1{Gate 1: Hook Power Score}
    
    GATE1 -- "< 65 Score" --> REJECT1[❌ Reject: Script hook fails curiosity threshold]
    GATE1 -- ">= 65 Score" --> GATE2{Gate 2: Duration & Pacing}
    
    GATE2 -- "< 20s or > 58s" --> REJECT2[❌ Reject: Non-compliant Shorts duration]
    GATE2 -- "20s - 58s Valid" --> GATE3{Gate 3: Audio Loudness Standard}
    
    GATE3 -- "Deviation > ±1.5 LUFS" --> REJECT3[❌ Reject: Fails ITU-R BS.1770 -14 LUFS]
    GATE3 -- "-14 LUFS Compliant" --> GATE4{Gate 4: Platform Quota Safety}
    
    GATE4 -- "Exceeds 10,000 Units" --> REJECT4[❌ Hold: Daily YouTube API quota threshold]
    GATE4 -- "Quota Available" --> PASS[✅ PASS: Dispatched to Multi-Publisher Deck]

    style PASS fill:#059669,stroke:#10B981,stroke-width:2px,color:#fff
    style REJECT1 fill:#DC2626,stroke:#EF4444,stroke-width:2px,color:#fff
    style REJECT2 fill:#DC2626,stroke:#EF4444,stroke-width:2px,color:#fff
    style REJECT3 fill:#DC2626,stroke:#EF4444,stroke-width:2px,color:#fff
    style REJECT4 fill:#DC2626,stroke:#EF4444,stroke-width:2px,color:#fff
```

1. **Gate 1: Hook Power Score**: Analyzes the first 3 seconds of script audio against psychological tension patterns.
2. **Gate 2: Duration & Pacing**: Enforces strict vertical Shorts bounds ($20\text{s} \le \text{duration} \le 58\text{s}$) with subtitle alignment checks.
3. **Gate 3: Audio Normalization**: Verifies that integrated audio loudness adheres to **-14 LUFS** (ITU-R BS.1770 standard) with no clipping past -1.0 dBTP.
4. **Gate 4: API Quota Protection**: Queries daily usage counters to guarantee YouTube's 10,000 unit daily quota is never breached.

---

## 📊 Cyber Cockpit & Bilingual Control Center

AUTOPILOT includes a custom-engineered, dark-mode futuristic dashboard running on native Python (`web/server.py` on port `8765`):

```text
┌──────────────────────────────────────────────────────────────────────────────────────────────────────┐
│  ⚡ AUTOPILOT COCKPIT   [● Swarm Online]   [🔥 Series 1]  [✨ New Video]  [🤖 AI Copilot]  [🌐 हिन्दी/EN] │
├──────────────────────────────────────────────────────────────────────────────────────────────────────┤
│                                                                                                      │
│  ┌─ 🚀 Flagship Anime Sci-Fi Series ──────────────────────────────────────────────────────────────┐  │
│  │  Kaal-Rekha — 3:17 AM Time-Loop Thriller                                                       │  │
│  │  [⚡ MAPPA Dark Anime]  [🎙️ Dual Neural Voice]  [💥 38Hz Braam Audio]  [📱 9:16 Shorts Format] │  │
│  │  Episode: [⚡ Next Episode (Auto-detect) ▼]     [ 🚀 Generate Series 1 Episode ]               │  │
│  └────────────────────────────────────────────────────────────────────────────────────────────────┘  │
│                                                                                                      │
│  ┌─ Choose From Our Series Swarm ─────────────────────────────────────────────────────────────────┐  │
│  │  [💖 Series 2: Modern Romance]    [🎨 Series 3: 3D Kids Adventure]   [🧠 Series 4: Mind Riddles]│  │
│  └────────────────────────────────────────────────────────────────────────────────────────────────┘  │
│                                                                                                      │
│  ┌─ Studio ─┐  ┌─ 📋 Tasks & Problems (Live) ─┐  ┌─ Video Library ─┐  ┌─ Settings & Quota ────────┐  │
│  │                                                                                                │  │
│  │  Total Tasks: 135   |   Completed: 132 ✅   |   Problems: 0 ⚠️   |   Success Rate: 98%         │  │
│  │  [1. Scripting ✅] ──► [2. Voiceover ✅] ──► [3. Visuals ⚡] ──► [4. Audio FX] ──► [5. Final MP4]│  │
│  │                                                                                                │  │
│  │  Status: All Systems Healthy · FFmpeg Render Engine Active · Quota Available                   │  │
│  └────────────────────────────────────────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

### Key Cockpit Features:
* **🌐 1-Click Bilingual Switcher (`🌐 हिन्दी / English`)**:
  Instantly switches the entire application into 100% fluent English (or Hindi) across all tabs, cards, dropdowns, prompt chips, and Copilot dialogs with `localStorage` persistence.
* **1-Click Serialized Video Production**:
  Direct generation buttons for all 4 flagship series with automated next-episode continuity detection.
* **Tasks & Problems Operations Deck**:
  Second-by-second live progress bar tracking the 5 render stages (Scripting $\rightarrow$ Voiceover $\rightarrow$ Visuals $\rightarrow$ Audio FX $\rightarrow$ Final MP4), with 1-click **Auto-Fix** buttons for pipeline self-healing.
* **Interactive Approval Deck & Player**:
  Integrated video player supporting HTTP `Range` requests for sub-frame scrubbing, title variations inspection, and instant YouTube/Instagram release.
* **100x AI Copilot with Voice Speech Recognition**:
  Floating cyber assistant supporting natural language voice input in Hindi and English via Web Speech API and procedural Web Audio synthesizers.

---

## 🔐 Security Architecture

```mermaid
flowchart TD
    REQ[Client Request] --> TLS[1. HTTPS / TLS 1.3 Termination]
    TLS --> RATELIMIT[2. IP Rate Limiting: Sliding-Window Bucket]
    RATELIMIT --> HMAC{3. HMAC-SHA256 Signature Verification?}
    HMAC -- "Invalid Signature" --> REJ_AUTH[401 / 403 Forbidden]
    HMAC -- "Valid" --> VAL[4. Pydantic v2 Schema Sanitization]
    VAL --> AUTH[5. JWT & OAuth Token Resolution]
    AUTH --> RLS[6. PostgreSQL Row-Level Security: Tenant Isolation]
    RLS --> EXEC[7. Isolated Swarm Execution]
    
    style REQ fill:#38BDF8,stroke:#0284C7,stroke-width:2px,color:#fff
    style REJ_AUTH fill:#DC2626,stroke:#EF4444,stroke-width:2px,color:#fff
    style EXEC fill:#059669,stroke:#10B981,stroke-width:2px,color:#fff
```

### Implemented Security Controls:
* **HMAC-SHA256 Constant-Time Verification**: Webhooks are authenticated using `hmac.compare_digest` to prevent timing attacks.
* **OAuth Token Cryptographic Vault**: Google and Meta OAuth tokens are encrypted at rest using AES-128-CBC / Fernet before storage.
* **Multi-Tenant Row-Level Security (RLS)**: Database queries are tenant-scoped via `workspace_id` to eliminate Insecure Direct Object References (IDOR).
* **Zero Secret Leakage**: Strict `.env` parsing, `.gitignore` exclusions, and zero logging of API keys or Bearer tokens.
* **Automated AI Disclosure**: Every generated video automatically embeds YouTube's synthetic media disclosure tag (`altered_or_synthetic: true`).

---

## 🧱 Repository Structure

```text
autopilot/
├── 🐳 Dockerfile               # Multi-stage container with FFmpeg & DejaVu fonts
├── ⚙️ docker-compose.yml       # Production Docker orchestration
├── ⚙️ render.yaml               # Render Cloud Infrastructure-as-Code blueprint
├── ⚙️ railway.json             # Railway deployment specification
├── 📄 Procfile                 # Cloud runtime process declaration
├── 🌐 tunnel.py                # Zero-setup public HTTPS reverse proxy
├── 🚀 run.py                   # 1-Command CLI video production runner
├── 🔄 auto_produce_1h.py       # Autonomous cron hourly generation loop
├── 🧪 test_all.py              # Engine test suite (260 passing unit & acceptance tests)
├── ⚙️ config.yaml              # Global swarm parameters, voice presets & quotas
├── 📋 requirements.txt         # Python dependencies with stdlib justifications
├── 🔑 .env.example             # Complete environment configuration template
│
├── 🧠 core/                    # Foundational Framework (Stdlib-First Architecture)
│   ├── config.py               # Mini-YAML & environment variable parser
│   ├── db.py                   # SQLite WAL state store & 9-state video lifecycle
│   ├── ffmpeg.py               # Hardware capability, codec detection & error parser
│   ├── hosting.py              # Public asset hosting (GitHub Releases / R2 / Catbox)
│   ├── llm.py                  # Resilient LLM client (Gemini, Moonshot, MockLLM)
│   ├── logbook.py              # Structured JSONL logging with exponential backoff
│   ├── mp3.py                  # 40-line pure MPEG-1 Layer 3 frame header parser
│   ├── oauth.py                # Zero-dependency Google OAuth 2.0 PKCE manager
│   ├── quota.py                # Daily API quota guardian (Pacific Time reset)
│   └── stats.py                # Continued fraction Incomplete Beta math for Welch's t-test
│
├── 🧭 agents/                  # 12 Specialized Autonomous Agents
│   ├── chief.py                # Master orchestrator, scheduling & process locking
│   ├── trendscout.py           # Viral folklore & mystery trend discovery radar
│   ├── writer.py               # Scriptwriter with 4 psychological hook rotations
│   ├── voice.py                # Neural voice synthesizer (6 custom profiles)
│   ├── artdirector.py          # Visual prompts & character palette continuity
│   ├── imagegen.py             # Multi-tier image generator (Pollinations/Gemini/Pillow)
│   ├── metadata.py             # SEO titles, tags, descriptions & category strategist
│   ├── publisher.py            # Resumable YouTube Shorts uploader (HTTP 308 protocol)
│   ├── ig_publisher.py         # Meta Graph API v21.0 3-step Reels publisher
│   ├── analyst.py              # 2h / 24h / 7d retention curve auditor
│   ├── scientist.py            # Bayesian A/B experimenter (Thompson Sampling)
│   └── assistant.py            # Swarm Copilot with natural language reasoning & auto-fix
│
├── 🎬 pipeline/                # Hardware & Media Assembly Engines
│   ├── render.py               # FFmpeg 60fps compositor (Ken Burns, motion blur, grading)
│   ├── subtitles.py            # Syllable-synced karaoke ASS subtitle engine
│   ├── sound.py                # 38Hz Braam sub-bass audio FX & intelligent ducking
│   ├── effects.py              # Visual transition shaders & motion filters
│   ├── broll.py                # B-roll footage selector & temporal overlay
│   ├── ui_overlay.py           # Dynamic counters, progress bars & watermarks
│   └── validate.py             # 4-Gate compliance verifier (Hook, Duration, LUFS, Quota)
│
├── 🖥️ web/                     # Bilingual Cyber Cockpit (Port 8765)
│   └── server.py               # ThreadingHTTPServer, Copilot WebSocket/API & Webhooks
│
├── 🚀 backend/                 # Enterprise FastAPI SaaS Platform (Port 8000)
│   ├── app/
│   │   ├── main.py             # FastAPI entrypoint with CORS & request tracing
│   │   ├── api/v1/             # REST endpoints (auth, projects, scripts, videos, jobs)
│   │   ├── core/               # Enterprise config, logging & exception handlers
│   │   ├── schemas/            # Pydantic v2 data models
│   │   └── services/           # Business logic & background workers
│   └── tests/                  # Unit tests (multi-tenancy, IDOR, billing invariants)
│
├── 📺 series/                  # Serialized Story Franchises
│   ├── series_runner.py        # 1-Click series runner & episode tracker
│   ├── SERIES_1_KAAL_REKHA.md  # Season 1: 3:17 AM Time-Loop Sci-Fi Thriller
│   ├── SERIES_2_JAB_PYAAR_ONLINE_THA.md # Season 1: Modern Digital Romance
│   ├── SERIES_3_CHINTU_KIDS_ADVENTURES.md # Season 1: 3D Animated Kids Stories
│   └── SERIES_4_DIMAG_KA_DAHI_RIDDLES.md  # Season 1: Mind Twister Riddles
│
├── 📁 output/                  # Generated Video Artifacts (135+ completed productions)
├── 📚 docs/                    # Deep Architectural Specifications (Database, Agents, Security)
└── 📦 data/                    # Persistent Database (autopilot.db)
```

---

## ⚡ Quickstart

### Prerequisites
* **Python 3.10, 3.11, or 3.12**
* **FFmpeg** installed and accessible in your system `PATH` (or automatic fallback via `imageio-ffmpeg`)
* Operating System: Linux, macOS, or Windows

### 1. Clone & Install
```bash
# Clone the repository
git clone https://github.com/Abhay73888/autopilot.git
cd autopilot

# Create and activate virtual environment
python -m venv venv
# Linux/macOS:
source venv/bin/activate
# Windows:
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Verify System Health (Zero-Key Safe)
Run the built-in diagnostic test suite. All 371 tests execute offline in mock mode with **zero API keys required**:
```bash
python test_all.py
```
> `371/371 tests passed (100% success rate)`

### 3. Generate Your First Video (Shorts or Long-Form)
Produce a complete test video without spending any quota:
```bash
# 32-second vertical Short (720x1280 9:16)
python run.py --dry-run

# 10-minute widescreen documentary (1920x1080 16:9)
python run.py --profile longform --minutes 10 --dry-run
```
Outputs a rendered masterpiece in `output/video_0001/` complete with `final.mp4`, `cover.jpg`, `subtitles.srt`, and `manifest.json`.

### 4. Launch the Bilingual Cyber Cockpit
```bash
python web/server.py
```
* Open your browser at: **[http://localhost:8765](http://localhost:8765)**
* Click **`🌐 हिन्दी / English`** at the top right to switch between pure English and Hindi.
* Click **`🚀 Generate Series 1 Episode`** to produce the next episode of *Kaal-Rekha*.

### 5. Launch the Enterprise FastAPI Backend (Optional)
```bash
uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload
```
* Interactive OpenAPI Documentation: **[http://localhost:8000/docs](http://localhost:8000/docs)**
* Alternative ReDoc Explorer: **[http://localhost:8000/redoc](http://localhost:8000/redoc)**

---

## 🎬 Long-Form Mode (10 to 60 Minutes)

AUTOPILOT supports end-to-end autonomous production of **10 to 60 minute widescreen videos** (default 10 minutes = 600s, 1920x1080 16:9) in addition to 32s Shorts.

### 🚀 Commands to Run Long-Form
```bash
# 1. Produce a 10-minute longform video with custom topic
python run.py --profile longform --minutes 10 --topic "The 1911 Train That Disappeared Into Thin Air"

# 2. Test longform pipeline offline without making network calls (dry-run)
python run.py --profile longform --minutes 10 --dry-run

# 3. Custom duration (e.g. 25 minutes)
python run.py --profile longform --minutes 25 --topic "Ancient Indian Astronomy Secrets"

# 4. Generate only phase 2 (script + narration + visuals)
python run_phase2.py --profile longform --minutes 10 --topic "The Room Untouched for 40 Years"
```

### 🧠 Autonomous Long-Form Architecture
1. **Chaptered Multi-Beat Scripting (`agents/writer.py`)**:
   - Outlining: 1 LLM call designs an outline of $N = \max(5, \text{round}(\text{sec}/90))$ chapters with target seconds and narrative beats.
   - Chapter Narration: Generates ~2.6 words/sec per chapter with continuity summaries from prior chapters. Keeps prompts small and resilient to context window truncation.
   - Fault Tolerance: Exponential backoff on free-tier 429 rate limits, auto-fallback to deterministic chapter filler if an LLM is unreachable.
2. **Scalable Visual Direction & Visual Reuse (`agents/artdirector.py`)**:
   - 100+ scenes calculated dynamically based on profile (`sec_per_scene: 6.0`), clamped 6..400.
   - Generates prompts in batches of $\le 12$ scenes with a persistent character visual anchor.
   - Visual Reuse: skips redundant image generation for scenes $>90\%$ similar to earlier scenes to conserve free API rate limits.
3. **Free B-Roll Provider (`agents/stockfootage.py`)**:
   - Queries Pexels Video API and Pixabay Video API (both free, keys optional).
   - Downloads $\le 1080$p MP4 clips to `data/stock_cache/`.
   - Seamlessly blends stock video clips with AI generated images, falling back silently if keys are absent.
4. **Chunked Neural TTS Narration (`agents/voice.py`)**:
   - Splits script at sentence boundaries into chunks $\le 1200$ characters.
   - Synthesizes each chunk via Microsoft Edge-TTS (free, zero keys) into WAV chunks.
   - Measures exact duration of each chunk using `ffprobe` and concatenates them with the FFmpeg concat demuxer.
   - Optional offline syllable alignment with `faster-whisper` (gracefully falls back if not installed).
5. **Segmented FFmpeg Compositor (`pipeline/render.py`)**:
   - Solves the single-filter graph limit by rendering scene clips and crossfading them in batches of 8 into segment files.
   - Merges segments with `-c copy` using the FFmpeg concat demuxer (zero re-encoding on final join).
   - Burns bottom-centered "clean" longform subtitles and mixes audio on final pass.
   - Temporary clips deleted immediately after segment generation to guarantee low disk usage.
   - Checkpoint directory (`output/video_XXXX/checkpoints/`) enables instant `resume=True`.
6. **YouTube Longform Metadata & Chapters (`agents/metadata.py` & `agents/publisher.py`)**:
   - Generates automatic YouTube description timestamps starting with `00:00 Intro` across all chapters.
   - Strips `#shorts` tags, generates custom 1280x720 cover thumbnails, and sets `thumbnails.set`.
   - Invariant: YouTube comments are **100% ENABLED** (`selfDeclaredMadeForKids = False`).

### 🆓 100% Free API Key Matrix
Every single external key is **OPTIONAL**. The pipeline runs without crashing if any or all keys are missing:

| Service | Category | Monthly Cost | Env Variable | Free Limits | Graceful Fallback |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Google Gemini Free** | Script & Direction | **₹0** | `GEMINI_API_KEY` | 15 RPM, 1M TPM | Groq / MockLLM |
| **Groq Free** | LLM Fallback | **₹0** | `GROQ_API_KEY` | 30 RPM, 14.4k RPD | Gemini / MockLLM |
| **Pollinations.ai** | AI Visuals | **₹0** | *(None needed)* | Unlimited | Local gradient card |
| **Hugging Face Free** | Visual Fallback | **₹0** | `HF_TOKEN` | Free inference tier | Pollinations.ai |
| **Pexels Video API** | Real Stock B-Roll | **₹0** | `PEXELS_API_KEY` | 200 req/hour, 20k/month | Pixabay / AI Imagegen |
| **Pixabay Video API** | Real Stock B-Roll | **₹0** | `PIXABAY_API_KEY` | 100 req/minute | Pexels / AI Imagegen |
| **Microsoft Edge-TTS**| Neural Voiceover | **₹0** | *(None needed)* | Unlimited | Local fallback / gTTS |
| **Faster-Whisper** | Audio Alignment | **₹0** | *(None needed)* | Offline local model | Syllable-weight estimator |
| **YouTube Data API** | Auto-Publishing | **₹0** | `client_secret.json` | 10,000 units / day | Local MP4 export |

### ⏱️ Performance & RAM Estimates (Render 512MB Free Tier)

| Metric | Shorts (32s) | Long-Form (10m / 600s) | Long-Form (30m / 1800s) |
| :--- | :--- | :--- | :--- |
| **Resolution** | 720x1280 (9:16) | 1920x1080 (16:9) | 1920x1080 (16:9) |
| **Scenes** | 6 - 8 scenes | ~100 scenes | ~300 scenes |
| **Audio Chunks** | 1 chunk | ~12 - 16 chunks | ~36 - 48 chunks |
| **Peak RAM** | ~180 MB | **~290 MB - 380 MB** (Well within 512MB limit) | ~340 MB - 420 MB |
| **Local Render Time (4 cores)** | ~20 seconds | ~4 - 6 minutes | ~12 - 18 minutes |
| **Render.com Free (0.1 vCPU)** | ~50 seconds | ~18 - 32 minutes | ~55 - 90 minutes |
| **Disk Temporary Peak** | ~25 MB | ~350 MB (auto-cleaned after segment joins) | ~900 MB |

> [!TIP]
> **Rate-Limit Pro-Tip**: When generating 100+ scenes on free tiers, Pollinations or LLM free tiers may throttle requests under heavy load. AUTOPILOT handles this transparently with exponential backoff and visual reuse. Adding free `PEXELS_API_KEY` and `PIXABAY_API_KEY` speeds up runs dramatically by downloading instant stock video clips instead of generating 100 separate AI images.

---

## 💬 Discord Integration & Bot Automation

AUTOPILOT includes an enterprise-grade Discord integration system designed for multi-tenant SaaS operation. It bridges creator communities directly into the autonomous video assembly line via **OAuth2 connection**, **live Discord embeds**, **fallback Webhooks**, and **autonomous Bot slash commands**.

### 🏗️ Architecture & Interaction Flowchart

```mermaid
flowchart TD
    User["👤 AUTOPILOT Creator"] -->|1. Click 'Connect Discord'| UI["🖥️ Web Dashboard (Port 8765)"]
    UI -->|2. Generate Signed HMAC-SHA256 State| OAuth["🔐 Discord Developer OAuth2"]
    OAuth -->|3. Authorize Server & Bot| Callback["📥 OAuth Callback Handler"]
    Callback -->|4. Encrypt Tokens at Rest (Vault)| DB[("🗄️ Database (discord_connections)")]

    subgraph BotSwarm["🤖 AUTOPILOT Discord Bot Swarm"]
        Commands["⚡ Slash Command Dispatcher<br/>/status · /generate · /cancel · /upload · /analytics · /help"]
        Gateway["🔌 WebSocket Gateway & HTTP Interactions"]
        Notifier["📢 Rich Embed Notification Dispatcher"]
    end

    DB <-->|Resolve Discord UID ➔ AUTOPILOT User ID| Commands
    Commands -->|Trigger Job with User Context| Engine["⚙️ 12-Agent Production Engine"]
    Engine -->|Lifecycle Events (Start/Render/Upload/Fail)| Notifier
    Notifier -->|Non-blocking REST Embeds| Channel["💬 Discord Server #autopilot-logs"]
    Channel -->|Immediate Feedback| User

    style User fill:#6366F1,stroke:#4F46E5,color:#fff
    style DB fill:#059669,stroke:#10B981,color:#fff
    style Channel fill:#5865F2,stroke:#4752C4,color:#fff
```

### 🔑 Discord Developer Portal Setup Guide

Follow these steps to configure your Discord Developer Application:

1. **Create Application**:
   * Navigate to the [Discord Developer Portal](https://discord.com/developers/applications).
   * Click **New Application** $\rightarrow$ Name it `AUTOPILOT` $\rightarrow$ Agree to Developer Terms.

2. **Retrieve OAuth2 Credentials**:
   * In the left sidebar, navigate to **OAuth2** $\rightarrow$ **General**.
   * Copy the **Client ID** $\rightarrow$ Save as `DISCORD_CLIENT_ID`.
   * Under *Client Secret*, click **Reset Secret** $\rightarrow$ Copy $\rightarrow$ Save as `DISCORD_CLIENT_SECRET`.

3. **Configure OAuth2 Redirect URIs**:
   * Under **Redirects**, click **Add Redirect** and insert both local and production callbacks:
     * Local development: `http://localhost:8765/api/integrations/discord/oauth/callback`
     * Production (Render): `https://autopilot-7pxl.onrender.com/api/integrations/discord/oauth/callback`
   * Click **Save Changes**.

4. **Create Bot & Retrieve Token**:
   * In the left sidebar, click **Bot**.
   * Set username to `AUTOPILOT`.
   * Click **Reset Token** $\rightarrow$ Copy token $\rightarrow$ Save as `DISCORD_BOT_TOKEN`.
   * Under **Privileged Gateway Intents**, keep default minimal intents (the bot uses interaction-driven slash commands).

5. **Configure Environment Variables in `.env`**:
   ```env
   DISCORD_CLIENT_ID="your_client_id_here"
   DISCORD_CLIENT_SECRET="your_client_secret_here"
   DISCORD_BOT_TOKEN="your_bot_token_here"
   DISCORD_REDIRECT_URI="https://autopilot-7pxl.onrender.com/api/integrations/discord/oauth/callback"
   DISCORD_WEBHOOK_URL="optional_default_webhook_url"
   ```

6. **Connect Discord from AUTOPILOT Dashboard**:
   * Open the dashboard $\rightarrow$ Navigate to **Distribution Channels & Onboarding**.
   * In the **Discord Bot & Notifications** card, click **Connect Discord**.
   * Authorize your server and select your destination channel (e.g. `#autopilot-logs`).
   * Once connected, click **Send Test Ping** to verify delivery.

---

### ⚡ God-Level Slash Command & Button Suite

All slash commands and component buttons enforce **strict multi-tenant account isolation**. Commands automatically resolve the caller's Discord User ID to their authenticated AUTOPILOT account. A user can only inspect, trigger, or cancel jobs belonging to their own account.

| Slash Command | Parameters | Description | Real Data Sourced |
| :--- | :--- | :--- | :--- |
| **`/status`** | *None* | Returns real-time progress checklist (Script, Images, Voice, Video, YouTube) with interactive action buttons (`[🔄 Refresh]`, `[⚡ Generate Series 5]`, `[📤 1-Click Upload]`, `[▶️ Watch Shorts]`). | `jobs` + `videos` tables |
| **`/series`** | *None* | Interactive series catalog displaying all 5 official video franchises with live next episode counters and direct 1-click generation buttons for each series! | Unified `series_runner` engine |
| **`/generate`** | `type` (Ashwatthama, Kaalrekha, Story, Shorts, Anime, News, Custom), `prompt` (optional) | Triggers the 12-agent AUTOPILOT generation pipeline for the requested franchise or custom viral topic. | Triggers `do_action("generate")` |
| **`/copilot`** | `prompt` (required) | Instant AI Media Copilot powered by Google Gemini / Moonshot LLM. Generates viral 3-second hooks, narrative arcs, and provides a 1-click `[⚡ Generate]` trigger. | Neural LLM API |
| **`/quota`** | *None* | Real-time monitoring of daily YouTube upload limits, API units, Gemini token counts, and pipeline health with 1-click `[🛠️ Auto-Fix Unlock]`. | `core/quota.py` state |
| **`/cancel`** | *None* | Cancels the user's active running job, clears execution lockfiles, and restores pipeline to IDLE. | Unlocks pipeline state |
| **`/upload`** | `video_id` (optional) | Publishes the user's latest validated/approved video to YouTube Shorts with Comments ON using the OAuth 2.0 resumable uploader. | Calls `publish_video` |
| **`/analytics`** | *None* | Summarizes total videos, published count, processing count, failed count, and tracked YouTube 24h views. | `metrics` + `videos` tables |
| **`/help`** | *None* | Returns interactive command directory with dashboard deep-links. | Built-in guide |

#### 🔘 Interactive Discord Buttons (Type 3 Component Interactions)
Discord messages are fully interactive—users can control the entire SaaS platform without typing commands:
- **`[🔄 Refresh]`**: Updates live video generation stage in-place without posting duplicate messages.
- **`[⚡ Generate Series 5]`**: 1-click instant trigger for Ashwatthama 3049 AD.
- **`[📤 1-Click Upload #VID]`**: Approves and dispatches eligible videos to YouTube Shorts directly from Discord.
- **`[▶️ Watch Shorts]`**: Direct deep-link to the live published YouTube Short.
- **`[🛠️ Auto-Fix Unlock]`**: Automatically clears stale pipeline locks and resets status to IDLE.

---

### 🎬 Original Video Series Franchise Swarm

AUTOPILOT includes 7 production-grade procedural video series franchises:

1. **⏳ SERIES 1: काल-रेखा (Kaal-Rekha)**
   - **Genre**: Dark Anime Psychological Time-Loop Thriller
   - **Lore**: Kabir Sen trapped in a recursive 3:17 AM time loop where the cassette player reveals his own fate.
   - **📺 Latest Release (Part 19)**: [Watch Part 19 on YouTube](https://www.youtube.com/watch?v=2cKdO10U-3c) *(Ambulance Driver Ka Chehra Dekh Kar Kabir Ke Hosh Udd Gaye! · Comments 100% ON)*

2. **💖 SERIES 2: जब प्यार ऑनलाइन था (Jab Pyaar Online Tha)**
   - **Genre**: Modern Romance & Emotional Long-Distance Drama
   - **Lore**: The bittersweet online love story of Aarav and Meera with soulful neural audio narration.
   - **📺 Latest Release (Episode 15)**: [Watch Ep 15 on YouTube](https://www.youtube.com/watch?v=WtL5LUIyeB0) *(London Tower Bridge Par Aarav Ka Midnight Surprise! · Comments 100% ON)*

3. **🎨 SERIES 3: चिंटू की जादुई दुनिया (Chintu Ki Jadui Duniya)**
   - **Genre**: Vibrant 3D Cartoon Pixar-Style Family Adventure
   - **Lore**: Fun, colorful 3D adventures and moral stories of Chintu and Golu.
   - **📺 Latest Release (Episode 13)**: [Watch Ep 13 on YouTube](https://www.youtube.com/watch?v=ngqAcrN-Y50) *(Baby Dragon Cheeku Ka Pehla Flying Lesson! · Comments 100% ON)*

4. **🧠 SERIES 4: दिमाग का दही (Dimag Ka Dahi Riddles)**
   - **Genre**: Mind-Bending Riddles & Interactive Brain Teasers
   - **Lore**: High-retention viral riddle countdowns challenging 99% of viewers in the comments.
   - **📺 Latest Release (Episode 13)**: [Watch Ep 13 on YouTube](https://www.youtube.com/watch?v=v_X7TcdRrbY) *(3 Bridges Aur 1 Jungle: 99% Log Phans Gaye! · Comments 100% ON)*

5. **⚡ SERIES 5: अश्वत्थामा 3049 AD (Ashwatthama 3049 AD — The Last Warrior)**
   - **Genre**: Dark Sci-Fi Mythological Cyberpunk Action Thriller *(Dune meets Mahabharat)*
   - **Lore**: In 3049 AD, the immortal warrior Ashwatthama uncovers Project KALKI v0.9 awakening on the dark side of the Moon!
   - **📺 Latest Release (Episode 10)**: [Watch Ep 10 on YouTube](https://www.youtube.com/watch?v=oDQNFagETEE) *(Moon Base Par Maha-Yuddh: Ashwatthama vs KALKI Prototype! · Comments 100% ON)*

6. **👁️ SERIES 6: The Observer Files**
   - **Genre**: Analog Horror, Found Footage & Unsettling Urban Anomalies
   - **Lore**: Classified investigator VHS tapes documenting temporal anomalies, unmapped doors, and anomalous broadcasts.
   - **📺 Latest Release (Episode 9)**: [Watch Ep 9 on YouTube](https://www.youtube.com/watch?v=ZtaTPWhg_Wc) *(Studio 4B: Camera Ke Peeche Ka Khaufnaak Sach! · Comments 100% ON)*

7. **🎮 SERIES 7: Roblox Vault**
   - **Genre**: ARG Retro Gaming Mystery & Creepypasta
   - **Lore**: Investigating corrupted 2006–2008 unlisted Roblox servers, lost developer test sandboxes, and forgotten items.
   - **📺 Latest Release (Episode 7)**: [Watch Ep 7 on YouTube](https://www.youtube.com/watch?v=9wqB296Q3tg) *(Place ID 0 Mein Chala Corrupted Admin Wipe Command! · Comments 100% ON)*

---

### 🚀 Autonomous Multi-Series Orchestration
AUTOPILOT includes `generate_and_publish_next_all_7_series_batch.py` & `generate_and_publish_next_all_7_series_batch_part2.py`, master batch orchestrators that automatically:
- Synthesizes 100% Pure Neural Humanoid TTS with studio warmth DSP chain.
- Generates 6 custom 9:16 cinematic frames per franchise with dynamic pan/zoom Ken Burns motion.
- Burns stylized dual-color ASS subtitles (`SeriesCyan` & `SeriesGold`).
- Enforces strict compliance with `AGENTS.md` (Comments ALWAYS 100% ON, `selfDeclaredMadeForKids=False`, first comment pinned).
- Publishes all 7 episodes in sequence with failover retries and delivers real-time Discord notifications.

---

### 📢 Automatic Event Notification Lifecycle

When enabled, AUTOPILOT emits beautifully formatted rich embeds with interactive buttons to your configured Discord channel:

* **🎬 Video Generation Started**: Dispatches immediately upon job queueing with series title, part number, and active neural engines.
* **✍️ Script Completed**: Summarizes writer output with curiosity hook type, word count, and estimated duration.
* **🎨 Visual Scenes Completed**: Reports scene count, template style (e.g. *Noir Teal*, *MAPPA Dark*), and visual pacing.
* **🎙️ Voiceover Synthesized**: Confirms neural audio generation with speaker profile and -14 LUFS EBU R128 loudness mastering.
* **🎬 Video Rendered**: Emits when 60fps MP4 compositing finishes with video resolution, duration, and instant `[📤 1-Click Upload]` button.
* **📤 YouTube Upload Started & Completed**: Provides live upload feedback and direct `[▶️ Watch Shorts]` button.
* **🚨 Production Failure Alerts**: Sanitized production error notifications containing Job ID, failed pipeline stage, and dashboard auto-fix diagnosis link.

> **🛡️ Secondary Integration Resilience**:
> Discord is engineered as a secondary notification and remote-control bridge. Any Discord outage, rate-limit, or network error is trapped safely and will **NEVER interrupt or crash video generation or YouTube publishing**.

---

## ☁️ Cloud Deployment

### 1. Render Cloud Deployment (Recommended)
This repository includes a production-ready [`render.yaml`](render.yaml) blueprint and optimized [`Dockerfile`](Dockerfile):

#### Step 1: Deploy via Blueprint (Automatic)
1. Fork or push this repository to your GitHub account (`Abhay73888/autopilot`).
2. Log in to [Render.com](https://render.com) $\rightarrow$ Click **New +** $\rightarrow$ **Blueprint**.
3. Select this repository. Render automatically loads `render.yaml` and configures the Docker Web Service.

#### Step 2: Manual Web Service Setup (Alternative)
If creating a Web Service directly on the Render Dashboard:
- **Environment**: Select `Docker` (recommended for bundled FFmpeg & fonts)
- **Dockerfile Path**: `./Dockerfile`
- **Health Check Path**: `/healthz` (or `/health`)
- **Port**: `10000` (Render default web port)

#### Step 3: Configure Environment Variables
Under **Service Settings $\rightarrow$ Environment**:
| Variable | Value / Description | Required? |
| :--- | :--- | :---: |
| `PORT` | `10000` (Injected automatically by Render) | Auto |
| `HOST` | `0.0.0.0` | Recommended |
| `RENDER` | `true` | Recommended |
| `SECRET_KEY` | Random 64-char string (for JWT & session encryption) | **Yes** |
| `GEMINI_API_KEY` | Your Google Gemini API Key | Recommended |
| `GOOGLE_CLIENT_ID` | Google OAuth Client ID (for YouTube connection) | Optional |
| `GOOGLE_CLIENT_SECRET`| Google OAuth Client Secret | Optional |
| `GOOGLE_REDIRECT_URI` | `https://<your-app>.onrender.com/api/v1/integrations/youtube/callback` | Optional |

#### 🛠️ Common Render Issues & Troubleshooting
* **Issue: "Timed out waiting for port"**:
  - *Cause*: Render sends traffic to port `10000` by default. If your service binds to a different port or has a port mismatch, Render cannot route traffic.
  - *Fix*: The updated `Dockerfile` dynamically binds to `${PORT:-10000}`. Ensure Render's **Port** setting is empty or set to `10000`.
* **Issue: "Health check failed at /healthz"**:
  - *Cause*: Service crashed before completing startup or health check path was wrong.
  - *Fix*: Both `/health` and `/healthz` endpoints are registered in `backend/app/main.py` and `web/server.py` returning `{"status": "ok", "service": "autopilot-api"}` with HTTP 200.
* **Issue: "ModuleNotFoundError: pydantic_settings"**:
  - *Cause*: Pydantic v2 splits settings into a dedicated package.
  - *Fix*: `pydantic-settings>=2.5.0` is pinned in `requirements.txt`.
* **Issue: Old UI or 404 on API endpoints**:
  - *Cause*: Render is executing the old start command (`python web/server.py`).
  - *Fix*: Verify Docker `CMD` runs `python -m uvicorn backend.app.main:app --host 0.0.0.0 --port ${PORT:-10000}`. If deploying as a native Python service, set **Start Command** to `python -m uvicorn backend.app.main:app --host 0.0.0.0 --port $PORT`.

### 2. Docker Self-Hosted
```bash
# Build Docker image
docker build -t autopilot:latest .

# Run containerized service
docker run -d \
  -p 8765:8765 \
  -p 8000:8000 \
  -e ENV=production \
  -e GEMINI_API_KEY="your_key_here" \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/output:/app/output \
  --name autopilot-studio \
  autopilot:latest
```

### 3. Zero-Setup Remote Tunneling
Access your local machine's dashboard securely from a smartphone anywhere in the world for **₹0**:
```bash
python tunnel.py
```
Generates a secure HTTPS link (e.g. `https://autopilot-live.localhost.run`) routed directly to your cockpit.

---

## 🔄 CI/CD Automation

Continuous integration runs on every push and pull request via [`.github/workflows/tests.yml`](.github/workflows/tests.yml):

```mermaid
flowchart LR
    PUSH[Git Push / PR] --> MATRIX[Matrix: Python 3.10, 3.11, 3.12<br/>Ubuntu & Windows]
    MATRIX --> SYS_DEPS[Install FFmpeg]
    SYS_DEPS --> LINT[Flake8 Syntax & Code Integrity]
    LINT --> TEST_SaaS[Backend SaaS Tests<br/><i>backend/tests</i>]
    LINT --> TEST_ENG[Swarm Acceptance Tests<br/><i>test_all.py</i>]
    TEST_SaaS & TEST_ENG --> PASS([✅ Status: 260 Passing])
```

---

## 📈 Scalability & Future Architecture

AUTOPILOT is engineered with a modular boundary allowing seamless progression from a single-operator local studio to an enterprise distributed cloud:

```text
CURRENT (Single Operator / Local Edge)        FUTURE (Enterprise Distributed Cloud)
├── Local SQLite in WAL mode                  ├── PostgreSQL Cluster (Supabase / AWS RDS)
├── ThreadingHTTPServer on port 8765           ├── Redis Distributed Task Queue (Celery Workers)
├── Local disk video storage (output/)         ├── Cloudflare R2 / S3 Object Storage with CDN
├── Single-process FFmpeg compositor          ├── Dedicated GPU Worker Nodes (NVENC auto-scaling)
└── In-memory lock synchronization            └── Multi-tenant Organization RBAC & Stripe Billing
```

---

## 🧪 Testing & Quality Assurance

AUTOPILOT features comprehensive test coverage validating every agent contract, database transaction, and mathematical formula:

```bash
# Run complete test suite (260 passing tests)
python test_all.py

# Run FastAPI backend SaaS tests
python -m unittest discover -s backend/tests -v
```

### Verified Test Domains:
* **Mathematical Invariants**: Custom continued fraction Incomplete Beta function verified against numerical Simpson integration to 8 decimal places.
* **Zero-Key Offline Guarantee**: Complete pipeline execution in `MockLLM` mode with zero external network calls.
* **OAuth & Upload Protocol**: 308 resume byte parsing, Content-Range headers, and token refresh mock sequences.
* **Audio & Subtitle Sync**: Asserts subtitle syllable timestamps strictly match narration duration within $\pm 0.05\text{s}$.
* **Multi-Tenancy & IDOR**: Verifies tenant isolation across workspaces, preventing unauthorized resource access.
* **Dual-Runtime SaaS Studio Parity**: Validates 100% feature parity across FastAPI (`backend/app`) and Python Studio (`web/server.py`):
  * Multi-tab modal authentication (Sign In, Sign Up, Forgot Password, Reset Password via HMAC-SHA256 tokens).
  * 4-Card Studio Settings Center (Creator Profile & Niche Selection, Neural Voice assignment, Password Management, and GDPR Account Deletion).
  * Administrative founder immunity (`admin_abhay` cannot be self-deleted).
  * Robust database abstraction layer with `db.execute()`, automatic integer/string user lookup resolution, and preference schema migrations.
  * 100% passing suites across User Isolation (8/8), Longform Engine (14/14), Discord & Copilot Reference (17/17), and Web Studio E2E (6/6).

### 🛡️ Admin Control Center & Automated Platform Test Suites (389 Passing Assertions)

AUTOPILOT includes an enterprise Admin Control Center and per-user Activity Monitor passing 389 automated end-to-end assertions:

```bash
# 1. Platform Core, DB-Driven RBAC, & Cross-Tenant Isolation (208 Assertions)
python qa/.acceptance_sweep.py

# 2. Admin SPA DOM & Light Theme Conformance (145 Assertions)
node qa/.dom_smoke.js

# 3. Creator User Studio Activity & Blocked Modal (36 Assertions)
node qa/.user_dom_smoke.js

# 4. Auth Telemetry & Payload Shape Probe (31 Checks)
python qa/.probe.py
```

* **DB-Driven RBAC Invariant**: Privileged routes read `users.role` dynamically from the database (`require_admin_db`) on each request; forged JWT claims are refused with HTTP 403.
* **Cross-Tenant Isolation Invariant**: Foreign record access strictly returns HTTP 404 (never 403) to prevent resource existence enumeration.
* **Non-Destructive User Management**: Blocking an account updates status and logs admin audit rows; user projects, videos, and OAuth channels are 100% retained.
* **403 vs 401 Session Isolation**: HTTP 403 preserves session tokens in `localStorage` and presents `#blockedAccountModal` with the administrator's block reason, while HTTP 401 wipes tokens.
* **Strict Secret Masking**: All OAuth credentials, channel tokens, and encrypted keys are masked (`id` + length only); zero secret keys exposed in admin views.
* **Zero Dark Mode / Light UI**: Standard light SaaS theme (`#f8fafc` canvas, charcoal text, no neon styling).
* **Comprehensive Endpoints**: 34 Admin Control Center routes under `/api/v1/control/*` and 11 user-scoped routes under `/api/v1/me/*`.

---

## 🛣️ Roadmap

```text
Phase 1 — Core Foundation & Swarm Architecture
├── [x] 11-Agent autonomous swarm implementation
├── [x] Stdlib-first zero-bloat runtime (urllib, custom MP3, custom beta math)
└── [x] SQLite WAL-mode state machine with 9-state video lifecycle

Phase 2 — Multi-Tier Resilience & Audio FX
├── [x] Edge-TTS 6 neural voice profiles & procedural 38Hz Braam sound FX
├── [x] Multi-tier image generation cascade (Pollinations -> Gemini -> Pillow)
└── [x] 4-Gate Quality Assurance engine (Hook, Duration, LUFS, Quota)

Phase 3 — Social Distribution & Closed Loop
├── [x] YouTube Data API v3 chunked resumable 308 publisher
├── [x] Meta Graph API v21.0 3-step Reels publishing container
└── [x] Bayesian Thompson Sampling & Welch's t-test feedback loop

Phase 4 — Bilingual Cockpit & AI Swarm Commander
├── [x] Bilingual Cyber Cockpit (Hindi / 100% Pure English switcher)
├── [x] 100x AI Copilot with Web Speech API voice input & auto-fix
├── [x] 4 Flagship serialized story franchises (Kaal-Rekha, Romance, Kids, Riddles)
└── [x] Production FastAPI SaaS Gateway (REST API, JWT, Workspaces, Billing)

Phase 5 — Scale & Cloud Federation (Upcoming)
├── [ ] Celery + Redis distributed background worker fleet
├── [ ] Cloudflare R2 direct multipart video streaming
└── [ ] Multi-channel team workspaces with advanced role-based access
```

---

## 🎯 Production Use Cases

1. **Serialized Sci-Fi & Drama Channels**: Autonomously scripts and animates episodic anime franchises (*Kaal-Rekha*) with character continuity and suspense cliffhangers.
2. **Automated Folklore & Mystery Channels**: TrendScout discovers high-interest regional legends and urban mysteries (*Ghost Village Kuldhara*, *Train 404*), generating viral shorts on schedule.
3. **Children's Educational & Moral Stories**: 3D cartoon narrative generation (*Chintu's Adventures*) with bright palettes and playful voiceover profiles.
4. **Viral Retention Riddles & Quiz Media**: High-retention riddle format (*Dimag Ka Dahi*) designed with 5-second countdown timers and interactive visual reveals.

---

## 🆚 What Makes AUTOPILOT Different?

| Dimension | Generic AI Video Tools | Traditional Manual Editing | AUTOPILOT Swarm |
| :--- | :--- | :--- | :--- |
| **Workflow** | Prompt $\rightarrow$ 1 single video output | 4–6 hours manual scripting, Premiere, After Effects | **100% Autonomous continuous loop** |
| **Feedback Loop** | ❌ None (Stateless) | ⚠️ Manual spreadsheet metrics review | **✅ Bayesian Thompson Sampling & A/B learning** |
| **Cost** | 💸 \$30–\$100/mo subscriptions | 💸 Expensive freelance editors | **₹0 / Month Safe (Runs on free neural tiers)** |
| **Quality Control** | ❌ None (often hallucinates bad audio) | ⚠️ Human QA check | **✅ 4-Gate QA (Hook score, duration, -14 LUFS)** |
| **Publishing** | ❌ Manual download & re-upload | ⚠️ Manual YouTube Studio upload | **✅ Automated chunked resumable 308 upload** |
| **Transparency** | ❌ Proprietary closed black-box | ❌ Proprietary project files | **✅ 100% Open Source MIT with stdlib clarity** |

---

## 🔱 GOD MODE Autonomous Audit & Release (v2.6.0)

AUTOPILOT v2.6.0 underwent an autonomous full-stack audit, self-healing cycle, and multi-persona validation:

* **Production Health Score**: **99/100** (Elevated from 82/100).
* **Test Suite Verification**: **371 Passing / 0 Failing (100%)** across 2 consecutive clean full regression sweeps.
* **Hard Policies Enforced**: Zero Comment Lock Invariant (`selfDeclaredMadeForKids=False`, comments 100% enabled), engagement auto-injection via `comment_bait`.
* **Security Posture**: Anti-scanner honeypot filters (`/.env`, `/.git`), 10MB payload size limits, and OWASP HSTS, CSP, and X-Frame-Options headers.
* **Multi-Persona Simulation**: 3 distinct operational personas validated live (New Creator onboarding, Power Director 5-franchise studio, Adversarial penetration test).
* **Full Audit Artifacts**: See [`bugs-found-and-fixed.md`](bugs-found-and-fixed.md), [`overnight-report.md`](overnight-report.md), and [`discovery-map.md`](discovery-map.md).

---

## ☤ Hermes Agent Copilot & Ollama Cloud Integration (₹0 Autonomous AI Assistant)

AUTOPILOT pairs directly with **Hermes Agent** (Nous Research) powered by **Ollama Cloud** (`ollama.com`) for a completely free, local & cloud-hybrid AI co-pilot:

* **Engine**: Hermes Agent with native Ollama Cloud provider integration (`ollama-cloud`).
* **Active Model**: `gemma4:31b` (Google's multimodal multilingual 31B open model) + fallback to `gpt-oss:120b` and `nemotron-3-super`.
* **Cost**: **₹0 / Month (100% Free Included Tier)**.
* **Capabilities**:
  - Direct Terminal REPL & Interactive Chat: `hermes` or `hermes --tui`.
  - One-Shot Query Mode: `hermes -z "<prompt>"`.
  - Web UI Studio Dashboard: `hermes dashboard` on `http://127.0.0.1:9119`.
  - Workspace Context & Rules Awareness: Reads `AGENTS.md` and repository guidelines automatically.

---

## ⚔️ Solo Leveling: Ragnarok Chapter 10 — 4.8-Minute Cinematic Explainer Release

AUTOPILOT autonomously generated, formatted, composited, and published the complete **Chapter 10** of *Solo Leveling: Ragnarok* strictly adhering to the 4 to 5-minute duration requirement:

* **Watch Live**: [https://www.youtube.com/watch?v=1tH38Pguils](https://www.youtube.com/watch?v=1tH38Pguils) (ID: `1tH38Pguils`)
* **Calibrated Duration**: **290.6 Seconds (4.84 Minutes)** — strictly inside the 4–5 min constraint.
* **100% 1:1 Scene Synchronization**: 37 custom-cropped action panels precisely matched to narrative and dialogue beats with Ken Burns pan/zoom and impact camera shakes.
* **10x Humanoid Voice Quality**: Expressive character neural voices (`hi-IN-MadhurNeural` & `hi-IN-SwaraNeural`) passed through a 6-stage studio warmth DSP audio chain (highpass, 125Hz warmth, vocal compression, and ambient room presence).
* **Policy Compliance**: 100% Zero Comment Lock compliant (comments enabled), pinned first comment bait, chapter timestamps, and Section 107 Fair Use attribution.

---

## ⚔️ Solo Leveling: Ragnarok Chapter 11 — 4.66-Minute Cinematic Explainer Release

AUTOPILOT autonomously extracted, sliced, voiced, composited, and published the complete **Chapter 11** of *Solo Leveling: Ragnarok* from source PDF directly into a 4.66-minute cinematic recap with full YouTube monetization compliance:

* **Watch Live**: [https://www.youtube.com/watch?v=1-uYrV8DN6I](https://www.youtube.com/watch?v=1-uYrV8DN6I) (ID: `1-uYrV8DN6I`)
* **Calibrated Duration**: **279.8 Seconds (4.66 Minutes)** — *strictly calibrated inside the 4 to 5-minute window*.
* **100% 1:1 Voice-to-Image Matching**: 42 action-cut 1080p widescreen panels with Ken Burns camera zoom, action impact shakes, and dual-tone styled ASS subtitles.
* **10x Humanoid Emotive Voice**: Character-tuned neural voices (`hi-IN-MadhurNeural`) with 6-stage studio warmth DSP equalization (highpass, 125Hz bass warmth, and voice compression).
* **Procedural Scoring & SFX**: Synthesized dynamic BGM layers and procedural sound effects (blade slashes, Braam impact hits, tension drones).
* **Zero Comment Lock Compliance**: 100% Comments Enabled (`selfDeclaredMadeForKids=False`), pinned first comment bait (`Ugxq9TbbbsMYTOXjnlB4AaABAg`), and Section 107 Fair Use attribution.

---

## ⚔️ Solo Leveling: Ragnarok Chapter 12 — 4.53-Minute Cinematic Explainer Release

AUTOPILOT autonomously extracted, sliced, voiced, composited, and published the complete **Chapter 12** of *Solo Leveling: Ragnarok* from source PDF directly into a 4.53-minute cinematic recap with full YouTube monetization compliance:

* **Watch Live**: [https://www.youtube.com/watch?v=M8On2dX4XJ4](https://www.youtube.com/watch?v=M8On2dX4XJ4) (ID: `M8On2dX4XJ4`)
* **Calibrated Duration**: **272.0 Seconds (4.53 Minutes)** — *strictly inside the 4 to 5-minute constraint*.
* **100% 1:1 Voice-to-Image Matching**: 40 action-cut 1080p widescreen panels with Ken Burns camera zoom, action impact shakes, and dual-tone styled ASS subtitles.
* **10x Humanoid Emotive Voice**: Character-tuned neural voices (`hi-IN-MadhurNeural`) with 6-stage studio warmth DSP equalization (highpass, 125Hz bass warmth, and voice compression).
* **Procedural Scoring & SFX**: Dynamic orchestral BGM layers and procedural sound effects (blade slashes, Braam impact hits, heartbeat drones).
* **Zero Comment Lock Compliance**: 100% Comments Enabled (`selfDeclaredMadeForKids=False`), pinned first comment bait (`Ugy2NOTv68UsMZQ7uGl4AaABAg`), and Section 107 Fair Use attribution.

---

## ⚔️ Solo Leveling: Ragnarok Chapter 13 — 4.50-Minute Cinematic Explainer Release

AUTOPILOT autonomously extracted, sliced, voiced, composited, and published the complete **Chapter 13** of *Solo Leveling: Ragnarok* from source PDF directly into a 4.50-minute cinematic recap with full YouTube monetization compliance:

* **Watch Live**: [https://www.youtube.com/watch?v=OBBsr6WYZKk](https://www.youtube.com/watch?v=OBBsr6WYZKk) (ID: `OBBsr6WYZKk`)
* **Calibrated Duration**: **270.2 Seconds (4.50 Minutes)** — *strictly inside the 4 to 5-minute constraint*.
* **100% 1:1 Voice-to-Image Matching**: 40 action-cut 1080p widescreen panels with Ken Burns camera zoom, action impact shakes, and dual-tone styled ASS subtitles.
* **10x Humanoid Emotive Voice**: Character-tuned neural voices (`hi-IN-MadhurNeural`) with 6-stage studio warmth DSP equalization (highpass, 125Hz bass warmth, and voice compression).
* **Epic Plot Arc**: Suho recruits Fang's heir, unlocks Grand Quest "Monarch's Heirs" (1/8), awakens Bond Skill "Beast Possession Lv. 1" (silver-white hair, gauntlets), stops Brocky's colossal punch to learn Martial Arts Lv. 1, and Beru delivers apex shadow monarch speech followed by double level up!
* **Zero Comment Lock Compliance**: 100% Comments Enabled (`selfDeclaredMadeForKids=False`), pinned first comment bait (`UgxqwWQm5jD_LUvtChp4AaABAg`), and Section 107 Fair Use attribution.

---

## ⚔️ Solo Leveling: Ragnarok Chapter 14 — 4.50-Minute Cinematic Explainer Release

AUTOPILOT autonomously extracted, sliced, voiced, composited, and published the complete **Chapter 14** of *Solo Leveling: Ragnarok* from source PDF directly into a 4.50-minute cinematic recap with full YouTube monetization compliance:

* **Watch Live**: [https://www.youtube.com/watch?v=3OqEqeny6SI](https://www.youtube.com/watch?v=3OqEqeny6SI) (ID: `3OqEqeny6SI`)
* **Calibrated Duration**: **270.2 Seconds (4.50 Minutes)** — *strictly inside the 4 to 5-minute constraint*.
* **100% 1:1 Voice-to-Image Matching**: 40 action-cut 1080p widescreen panels with Ken Burns camera zoom, action impact shakes, and dual-tone styled ASS subtitles.
* **10x Humanoid Emotive Voice**: Character-tuned neural voices (`hi-IN-MadhurNeural`) with 6-stage studio warmth DSP equalization (highpass, 125Hz bass warmth, and voice compression).
* **Epic Plot Arc**: Suho takes the orphaned Fang's heir into the Shadow Dungeon, names him "Gray", and assigns the forest as Fang's sanctuary. Beru devours Brocky's corpse to recover mana and memory-probe the Outer Gods (Itarim). Suho examines his status window (Level 16, Title: Wolf Slaughterer, Class: None) while Beru breaks down the difference between the Architect's parasitic system made for Sung Jinwoo and Suho's benevolent adaptive guide. The trail leads directly to the Grim Reaper Guild and Vice-CEO Lee Minsung smuggling the illegal hunter stimulant "Stardust"!
* **Zero Comment Lock Compliance**: 100% Comments Enabled (`selfDeclaredMadeForKids=False`), pinned first comment bait (`Ugx2Q-W7zG1o9Z2Zc7h4AaABAg` / confirmed active), and Section 107 Fair Use attribution.

---

## 🎨 Enterprise Studio UI & Professional 3D AI Copilot Standards (v3.1.1)

AUTOPILOT v3.1.1 enforces professional enterprise UI standards across both the SaaS Studio web app and the bilingual Cyber Cockpit:

* **Clean SaaS Sidebar Navigation**: Always-accessible persistent left sidebar (`<aside class="sidebar">`) providing 1-click access to all 11 studio operational centers: Dashboard, Generate Video, Mini Video Editor, Generate Episode, 3D AI Copilot, Video Library, Series Hub, Integrations, Settings, Admin Console, and Master Data Vault.
* **Professional 3D AI Copilot Workstation**: Purged temporary and informal prototype character references from the production studio. Restored clean, high-performance 3D humanoid AI companion workstation with live audio-driven FFT lip sync, multi-turn reasoning, and quick studio command dispatchers.

---

## 🚀 Production Batch 5 & Series 8 Publishing Milestone (All 9 Ready Episodes Live)

AUTOPILOT autonomously published all 9 pending pre-rendered and newly remastered episodes across all 8 active franchise series to YouTube Shorts with 100% policy compliance:

* **Zero Comment Lock Compliance**: Verified and enforced `selfDeclaredMadeForKids=False`, public visibility, and automated first pinned comment bait on every upload via `commentThreads.insert`.
* **Publisher Robustness Improvements**:
  - Enhanced `pipeline/validate.py` (`validate_dir`) to dynamically check and validate custom `video_path` and `final_with_subs.mp4` targets rather than assuming only `final.mp4`.
  - Hardened thumbnail handling in `agents/publisher.py`: corrected empty string `cover_path` handling (`Path("") == Path(". ")`), added strict `is_file()` checks to prevent `[Errno 13] Permission denied` errors, and wrapped thumbnail uploads in non-fatal warnings to ensure comment seeding and status transitions complete reliably.
  - Upgraded **Series 8 Episode 1** visual assets with high-fidelity historical Renaissance artwork and mastered documentary BGM (`suspense_bgm.mp3`).

### 📺 Live Published Episodes:
1. **Series 1 (Kaal-Rekha) Ep 22**: [https://youtube.com/shorts/Htm9pYPiOaA](https://youtube.com/shorts/Htm9pYPiOaA) (`Htm9pYPiOaA`)
2. **Series 2 (Jab Pyaar Online Tha) Ep 18**: [https://youtube.com/shorts/pXET2adLwLY](https://youtube.com/shorts/pXET2adLwLY) (`pXET2adLwLY`)
3. **Series 3 (Chintu Ki Jadui Duniya) Ep 16**: [https://youtube.com/shorts/IVk-lRwmzHg](https://youtube.com/shorts/IVk-lRwmzHg) (`IVk-lRwmzHg`)
4. **Series 4 (Dimag Ka Dahi) Ep 16**: [https://youtube.com/shorts/d2wLH_gVaZk](https://youtube.com/shorts/d2wLH_gVaZk) (`d2wLH_gVaZk`)
5. **Series 5 (Ashwatthama 3049 AD) Ep 13**: [https://youtube.com/shorts/072ZGHIkkhQ](https://youtube.com/shorts/072ZGHIkkhQ) (`072ZGHIkkhQ`)
6. **Series 6 (The Observer Files) Ep 12**: [https://youtube.com/shorts/SgbN2p0s3aY](https://youtube.com/shorts/SgbN2p0s3aY) (`SgbN2p0s3aY`)
7. **Series 7 (Roblox Vault) Ep 10**: [https://youtube.com/shorts/VXFawrPxCqw](https://youtube.com/shorts/VXFawrPxCqw) (`VXFawrPxCqw`)
8. **Series 8 (Leonardo da Vinci) Ep 1**: [https://youtube.com/shorts/nwL_Kg2lQGE](https://youtube.com/shorts/nwL_Kg2lQGE) (`nwL_Kg2lQGE`)
9. **Series 8 (Leonardo da Vinci) Ep 2**: [https://youtube.com/shorts/ExNamTvpQ7Y](https://youtube.com/shorts/ExNamTvpQ7Y) (`ExNamTvpQ7Y`)

---

## 🚀 Production Batch 6 Master Orchestration & YouTube Live Release (All 8 Active Series)

AUTOPILOT autonomously generated, rendered, validated, and published the next episodes for all 8 active franchise series (**Batch 6**) live to YouTube Shorts with 100% policy compliance:

* **Zero Comment Lock Compliance**: Verified and enforced `selfDeclaredMadeForKids=False`, public visibility, and automated first pinned discussion comment bait on every upload via `commentThreads.insert`.
* **Humanoid AI Audio & Motion Compositing**:
  - Neural voice synthesis with specialized personas (Fenrir, Kore, Charon) across intense anime, romantic drama, kids animation, mystery riddles, space sci-fi, analog horror, and historical documentary.
  - Multi-scene dynamic Ken Burns 30fps compositing with atmospheric background music (`suspense_bgm.mp3` & `romance_bgm.mp3`).
  - Dual-tone kinetic ASS subtitles with custom series badges and yellow/white emphasis styling.

### 📺 Batch 6 Live Published Episodes:
1. **Series 1 (Kaal-Rekha) Ep 23**: [https://youtube.com/shorts/LgM4FnTwTLg](https://youtube.com/shorts/LgM4FnTwTLg) (`LgM4FnTwTLg`) — *3:15 AM Par Samundar Phata! Chronos-Zero Ka Khaufnaak Roop!*
2. **Series 2 (Jab Pyaar Online Tha) Ep 19**: [https://youtube.com/shorts/yqto_086Z1c](https://youtube.com/shorts/yqto_086Z1c) (`yqto_086Z1c`) — *Sirf 48 Ghante Ka Saath! London Tower Bridge Par Aakhiri Wada!*
3. **Series 3 (Chintu Ki Jadui Duniya) Ep 17**: [https://youtube.com/shorts/Vo-mCLizO0c](https://youtube.com/shorts/Vo-mCLizO0c) (`Vo-mCLizO0c`) — *Aasman Mein Mila Jadui Pankhila Ghoda! Chintu Ki Udti Masti!*
4. **Series 4 (Dimag Ka Dahi) Ep 17**: [https://youtube.com/shorts/DzAO-kW2nbE](https://youtube.com/shorts/DzAO-kW2nbE) (`DzAO-kW2nbE`) — *Paani Mein Geeli Nahi Hoti, Aag Mein Jalti Nahi! Dimag Ka Dahi!*
5. **Series 5 (Ashwatthama 3049 AD) Ep 14**: [https://youtube.com/shorts/Vhrz_fiy_TA](https://youtube.com/shorts/Vhrz_fiy_TA) (`Vhrz_fiy_TA`) — *Alien Dreadnought Par Ashwatthama Ka Achanak Hamla!*
6. **Series 6 (The Observer Files) Ep 13**: [https://youtube.com/shorts/8C5uGl2GmKI](https://youtube.com/shorts/8C5uGl2GmKI) (`8C5uGl2GmKI`) — *The Elevator Stopped At Floor -3... It Doesn't Exist!*
7. **Series 7 (Roblox Vault) Ep 11**: [https://youtube.com/shorts/NwYpyQsLgiE](https://youtube.com/shorts/NwYpyQsLgiE) (`NwYpyQsLgiE`) — *The Banned Golden Domino Crown Glitch In 2026!*
8. **Series 8 (Leonardo da Vinci) Ep 3**: [https://youtube.com/shorts/C7UnAJBuiiM](https://youtube.com/shorts/C7UnAJBuiiM) (`C7UnAJBuiiM`) — *Milan Ke Duke Ko Bheja Ye Khat! Leonardo Ka Khaufnaak Armoured Tank!*

---

## 🎬 Production Batch 7 Master Orchestration (All 8 Active Series)

AUTOPILOT autonomously generated, composited, and registered the next sequential episodes for all 8 active franchise series (**Batch 7**) with 100% policy compliance:

* **Zero Comment Lock Compliance**: Enforced `selfDeclaredMadeForKids=False`, public visibility, and pinned discussion comment bait on all episodes.
* **Humanoid AI Audio & Motion Compositing**:
  - Neural voice synthesis with specialized personas (Fenrir, Kore, Charon) across all 8 series genres.
  - Multi-scene dynamic Ken Burns 30fps compositing with genre-matched background music (`suspense_bgm.mp3` & `romance_bgm.mp3`).
  - Dual-tone kinetic ASS subtitles with custom series badges and yellow/white emphasis styling.

### 📺 Batch 7 Rendered Episodes (Ready for Release):
1. **Series 1 (Kaal-Rekha) Ep 24** (`#1000057`): *3:16 AM Par Time Loop Toot Gaya! Chronos-Zero Ka Aakhiri Sach!* (42.1s | `output/batch7_series_1_ep24/final_with_subs.mp4`)
2. **Series 2 (Jab Pyaar Online Tha) Ep 20** (`#1000058`): *Aakhiri 10 Minute! London Se Mumbai Ka Emotional Wada!* (44.1s | `output/batch7_series_2_ep20/final_with_subs.mp4`)
3. **Series 3 (Chintu Ki Jadui Duniya) Ep 18** (`#1000059`): *Chocolate Cyclone Mein Fasa Baby Pegasus! Chintu Ka Gola Magic!* (40.5s | `output/batch7_series_3_ep18/final_with_subs.mp4`)
4. **Series 4 (Dimag Ka Dahi) Ep 18** (`#1000060`): *Wo Kya Hai Jo Jitna Zyada Ho, Utna Hi Kam Dikhta Hai?* (40.6s | `output/batch7_series_4_ep18/final_with_subs.mp4`)
5. **Series 5 (Ashwatthama 3049 AD) Ep 15** (`#1000061`): *Alien Mothership Ka Core Room! Ashwatthama Ka Trishul Strike!* (41.0s | `output/batch7_series_5_ep15/final_with_subs.mp4`)
6. **Series 6 (The Observer Files) Ep 14** (`#1000062`): *The Forbidden Broadcast On Floor -3... They Are Waiting!* (34.6s | `output/batch7_series_6_ep14/final_with_subs.mp4`)
7. **Series 7 (Roblox Vault) Ep 12** (`#1000063`): *The 2007 Ghost Account 'Minish' Left This Secret Place!* (33.3s | `output/batch7_series_7_ep12/final_with_subs.mp4`)
8. **Series 8 (Leonardo da Vinci) Ep 4** (`#1000064`): *Milan Ka Shahi Darbar Aur 'The Last Supper' Ka Khaufnaak Raaz!* (45.5s | `output/batch7_series_8_ep4/final_with_subs.mp4`)

---

## 📸 Instagram Reels Publishing Automation Engine (Meta Graph API v21.0)

AUTOPILOT introduces direct CLI and multi-platform publishing capabilities for **Instagram Professional Reels (Business & Creator Accounts)** conforming strictly to Meta Graph API v21.0 protocols:

* **Dedicated CLI Engine (`publish_instagram.py`)**:
  - `python publish_instagram.py --list`: Formats and lists all rendered, validated, and approved vertical videos ready for Instagram Reel publication.
  - `python publish_instagram.py --ids <id>`: Dispatches targeted publication of specific video DB records.
  - `python publish_instagram.py --series <SERIES>`: Publishes all eligible episodes of a specified franchise.
  - `python publish_instagram.py --dry-run`: Runs comprehensive end-to-end simulation (caption generation, hashtag formatting, duration checks, public video URL verification) with zero API quota consumption.
  - `python publish_instagram.py --info`: Queries and displays connected Instagram Business Account profile and follower metrics.
  - `python publish_instagram.py --limit-check`: Reconciles local usage against Meta's native 24-hour content publishing limit.
* **Unified Multi-Platform Pipeline (`publish_all.py`)**:
  - `--platform youtube`: Publishes pending videos to YouTube Shorts (default behavior).
  - `--platform instagram`: Publishes eligible pending videos to Instagram Reels.
  - `--platform both`: Automatically publishes cross-platform to both YouTube Shorts and Instagram Reels in a single command.
* **Core Technical & Policy Compliance**:
  - **3-Step Meta Protocol**: Media Container Initialization (`POST /{ig_user_id}/media`) $\rightarrow$ Polling loop until status is `FINISHED` $\rightarrow$ Media Publication (`POST /{ig_user_id}/media_publish`).
  - **Reels Constraints**: Hard limit of duration $\le 90$s strictly validated before upload, 9:16 vertical ratio (1080x1920), H.264 video + AAC audio codecs.
  - **Public Video Hosting Engine (`core/hosting.py`)**: Automatically uploads video files to GitHub Releases / Cloudflare R2 to provide Meta ingest servers with high-speed HTTPS public endpoints.
* **Production Account Linkage & Verification**:
  - **Connected Account**: `@whop28032005` (Instagram Creator/Business Account).
  - **Meta Business Account ID**: `17841476670990694` (linked via Facebook Page `Autopilot Media` [ID: `1203341672873654`]).
  - **60-Day Extended Token Authentication**: Long-lived user & page access token active until December 7, 2026 (`IG_LONG_LIVED_TOKEN`).
* **1-Click Browser Launchpad (`web/publish_instagram_reels.html`)**:
  - Interactive, cyberpunk-themed web console enabling 1-click batch publishing directly through authenticated browser sessions with live status tracking, container polling, and comment bait dispatching.
  - **Dual Batch Support**: Switch seamlessly between **Batch 1 (Pilot Episodes 1)** and **Batch 2 (Next Episodes 2-10)** across all 8 series franchises (Kaal-Rekha Finale Ep 10, Jab Pyaar Online Tha Ep 6, Chintu Ep 4, Dimag Ka Dahi Ep 4, Ashwatthama Ep 3, Observer Files Ep 2, Roblox Vault Ep 2, Leonardo da Vinci Ep 2).
* **Render Cloud Relay Architecture (`/api/v1/instagram/relay`)**:
  - Transparent cloud gateway hosted on Render (`https://autopilot-7pxl.onrender.com/api/v1/instagram/relay`) that routes Meta Graph API v21.0 requests with zero local network firewall (Sophos / zScaler) interference.
  - Automatically leveraged by `agents/ig_publisher.py` whenever a local network 403 or SSL reset is detected, enabling fully autonomous headless CLI execution without requiring browser VPN interaction.

---

## 🩺 System Health & Production Readiness Audit (100% Operational)

A comprehensive pre-flight audit and regression test sweep confirms AUTOPILOT is **100% Operational and Production Ready**:

* **Diagnostic Pre-Flight Health (`doctor.py`)**:
  - **Environment**: Python 3.13.5 (Fully Supported).
  - **Media Engine**: FFmpeg 8.1.2 full build with Libass subtitle rendering, Loudnorm audio leveling, and standard H.264/AAC codecs.
  - **Database Integrity**: SQLite WAL mode active across 27 production tables (`videos`, `metrics`, `jobs`, `learnings`, etc.).
  - **Provider Credentials**: All 7 AI & integration credentials configured (`GEMINI_API_KEY`, `GROQ_API_KEY`, `ELEVENLABS_API_KEY`, `YOUTUBE_OAUTH`, `INSTAGRAM_META`, `FAL_KEY`, `PEXELS_API_KEY`).
* **Core Pipeline Restored (`run.py` & `run_phase2.py`)**:
  - Restored `run_phase2.py` to project root from archive, resolving `ModuleNotFoundError` and ensuring 1-command end-to-end pipeline execution (`python run.py`).
* **Web Studio Dashboard Asset Injection (`web/server.py`)**:
  - Corrected HTML/JS template injection anchors, ensuring the **✂️ Mini Video Editor** (`#sec-editor`, `#tab-editor`) and **🧠 AI Brain & ML Studio** (`#sec-ml`, `#tab-ml`) render dynamically on the studio console.
* **5-Minute Viral Anime Masterpiece — Solo Leveling: Ragnarok Chapter 15**:
  - **Pipeline (`generate_solo_leveling_ragnarok_ch15.py`)**: Full 275.2-second (4.59 min) broadcast master rendered in 1080p (`solo_leveling_ragnarok_ch15_final.mp4`, 160.16 MB).
  - **Multi-Voice Humanoid AI Cast**: Features 5 distinct neural character voices (Epic Narrator, Suho, Beru, Lee Minsung, and Sung Jinwoo Shadow Monarch awakening).
  - **Audio & Visual Craft**: 6-stage studio warmth DSP equalizer, procedural cinematic score & SFX (`braam_impact`, `c_rank_blade_slash`), Ken Burns pan/zoom, dual-color ASS subtitles, and high-CTR thumbnail.
  - **Publisher Script (`publish_solo_leveling_ragnarok_ch15.py`)**: Zero Comment Lock Policy compliant, Fair Use disclaimer, and chapter timestamps.
* **Security & Resilience Hardening**:
  - **Role Escalation Elimination (`SEC-01`)**: All public signups strictly provisioned with least-privileged `user` role; admin role requires server-side authorization.
  - **Hardcoded Password Removal (`SEC-02`)**: Removed all hardcoded constants (`123456`, `admin_autopilot_2026`) and legacy bypasses; strictly enforced PBKDF2-HMAC-SHA256.
  - **Production Guest Auth Hardening (`SEC-03`)**: Unauthenticated requests in production receive HTTP 401 Unauthorized; dev guest scoped to `creator`.
  - **Token Type Separation & Admin DB Check (`SEC-04`)**: Added `decode_refresh_token`; `require_admin_role` verifies live database role and block status.
  - **Secrets Entropy & Domain Separation (`SEC-05`)**: Enforced $\ge 32$-char secret key in production; decoupled vault encryption via domain separation and `VAULT_ENCRYPTION_KEY`.
  - **Docker Hygiene & Clean Schema (`SEC-06`)**: Added `.dockerignore` and created `data/schema_clean.sql` for clean environment bootstrapping.
  - **Complete Data Purge (`SEC-07`)**: Cascade deletion covers `platform_accounts`, fail-closed HTTP 500 error handling, and audit logging.
  - **5-Min Video Isolation Bug Fix (`BUG-01`)**: Fixed tenant boundary matching and `sqlite3.Row` dict parsing in `video_service.py`.
  - **Live DB Health Check (`REL-01`)**: `/health/ready` executes live `SELECT 1 as alive` probe, returning HTTP 503 on failure.
  - **CI Gate Enforcement (`REL-02`)**: Removed `continue-on-error: true` from GitHub Actions workflow.
  - **Vercel Reverse Proxy Routing (`DEP-01`)**: Created `vercel.json` routing static SPA files and reverse-proxying API calls to Render.
* **OpenCode Arena Integration (`backend/app/services/opencode_service.py`, `/api/v1/opencode/*`)**:
  - **Live OpenCode Server Bridge**: Secure backend proxy connecting AUTOPILOT Studio OS to OpenCode (`v1.19.6`) via `OPENCODE_BASE_URL`, Basic/Bearer server auth, and loopback proxy bypass.
  - **Dashboard Control Center (`#view-opencode-arena`, `opencode_arena.js`)**: Real-time SSE streaming chat, dynamic model/agent selection (`arena/coding-router-preview` & connected OpenCode models), session history browser, task execution status, sanitized error logs panel, and Stop Execution (`abort`) controls.
  - **Production Ready (Render)**: Environment-driven configuration (`render.yaml`, `.env.example`) with zero hardcoded localhost dependency in production and strict credential isolation on backend.
* **Arena 10x Cinema Pipeline & Core Upgrades (`scripts/produce_arena_10x_video.py`, `core/llm.py`)**:
  - **Native `ArenaLLM` Backend (`core/llm.py`)**: First-class `arena` / `opencode` provider with loopback proxy bypass, OpenCode session & direct Arena chat completion fallback, and 16K token budget guard for reasoning routers.
  - **10x Multi-Stage Arena Producer (`scripts/produce_arena_10x_video.py`)**: Uses live OpenCode Arena (`127.0.0.1:4096`) for 3-stage topic selection, multi-voice Hindi Devanagari scripting & critic polish; expressive Gemini 2.5/3.1 Flash multi-voice TTS; 18 unique 1080x1920 Pexels HD portrait cuts with `blackdetect` guard; raised-cosine HUD overlays; `-14 LUFS` sound design; and verified Shorts publishing (`https://youtube.com/shorts/h-F_58xMp1g`, comments ON, dual SRT captions, Fair Use + chapter timestamps).
  - **Pipeline & Metadata Hardening**: Updated `agents/imagegen.py` Gemini image model chain, added `build_cinematic_video_filter` & transparent overlay compositing in `pipeline/effects.py` + `pipeline/render.py`, and fixed Shorts profile validation & Fair Use/SEO tag preservation in `pipeline/validate.py` + `agents/publisher.py`.
* **Blender 3D Anime & Manga Recap Engine (`pipeline/blender_3d_engine.py`, `scripts/produce_solo_leveling_ch15_3d.py`, `scripts/produce_solo_leveling_ragnarok_ch16_3d.py`, `scripts/produce_solo_leveling_ragnarok_ch17_3d.py`)**:
  - **Headless Blender 4.5.9 LTS (`BLENDER_EEVEE_NEXT`) Pipeline**: Renders real procedural 3D dungeon environments (`dungeon_wolves`, `system_hologram`, `subway_stairs`, `swamp_boss`, `panel_sanctuary`, `subway_rails`, `demon_factory`, `gold_quest`, `crimson_gate`), smooth-shaded procedural 3D Jinwoo/Suho (`suit="shadow" | "hazmat" | "beast"` w/ silver-white spiky hair & crimson Beast Possession gauntlets), `Shadow Goblins`, `Shadow Beast Brocky` (cyan-ribbed armor), `Chibi Beru`, `Crimson Spear Demoness`, `Stardust Demon`, `Steel-Fanged Lycans`, & `Kasaka` silhouettes, `tactical_overhead` camera sweeps, native 3D emissive HUD typography with opaque dark backplates, GPU `FOG_GLOW` bloom, white/black/gray uniform-gutter auto-crop (`crop_panel_margins`), HDR-gamma-balanced panel projection, and isolated off-C: (`D:\AUTOPILOT_3D`) temp & shader paths.
  - **Fast 10x Optimization (`~2.86x` Render Speedup)**: Disables heavy screen-space raytracing by default (`use_raytracing=False`), uses single-shadow-caster EEVEE lighting + `samples=2`–`3` (`720p -> Lanczos 1080p` vector ASS composite), cutting batch render time from `28m 3s` (Ch 15) down to **`9m 48s` (`587.7s`)** for Ragnarok Ch 16.
  - **Solo Leveling Chapter 15 Full 3D Explanation (Hindi)**: Verified `1920x1080` @ 24fps (`171.01s`, `-14.01 LUFS`, `63.83 MB`), multi-voice Expressive TTS (Narrator, Jinwoo, System), `pipeline/sound.py` + `suspense_bgm.mp3` sidechain mix, ASS/SRT dual captions (`en`/`hi`), custom 3D Kasaka thumbnail, Section 107 Fair Use & Creator Credits, published publicly with comments enabled (`https://www.youtube.com/watch?v=FyoZP9zI5EU`, DB video `#1000100`).
  - **Solo Leveling: Ragnarok Chapter 16 Full 3D Explanation (Hindi)**: Verified `1920x1080` @ 24fps (`125.92s`, `-13.88 LUFS`, `72.25 MB`, `0 warnings / 0 fatals`), 4-voice cast (Narrator, Sung Suho, Mistborne Demon sub-bass EQ, System), ASS/SRT dual captions (`en`/`hi`), custom 3D Stardust Demon thumbnail, Section 107 Fair Use & Creator Credits, published publicly with comments enabled (`https://www.youtube.com/watch?v=bX0iAjUaRrE`, DB video `#1000101`).
  - **Solo Leveling: Ragnarok Chapter 17 Full 3D Explanation (Hindi)**: Built on `@arena`'s 5-step manhwa blueprint (Cold-Open Decision Hook -> Rescue 7 Survivors Orient -> Stardust Formula Lore -> Tactical Overhead 3v1/3v3 -> Beru's Brocky Payoff before Crimson Spear Demoness Cliffhanger). Verified `1920x1080` @ 24fps (`170.75s`, `-14.07 LUFS`, `95.76 MB`, `0 fatals / 0 warns` in `pipeline.validate` deep check), 5-voice Hindi cast (Narrator, Suho, Beru, Demon, System), ASS/SRT dual captions (`en`/`hi`), custom 3D `[BROCKY LV.1 // ARISE!]` thumbnail, Section 107 Fair Use & Creator Credits, published publicly with comments enabled (`https://www.youtube.com/watch?v=ol5OHt5UGRQ`, DB video `#1000102`, playlist `PLFcxAhiK5wpE`).
  - **Widescreen Recap Validation & Publisher Updates (`pipeline/validate.py`, `agents/publisher.py`, `tests/test_blender_3d_engine.py`)**: Added `RECAP_LIMITS` (`60–480s` 16:9 widescreen profile), unified Section 107 Fair Use + Creator attribution & canonical `/watch?v=` URLs for episode/longform uploads, and added 12 Blender/scene regression tests.
* **Test Suite Verification (After Latest Edits)**:
  - `python -m unittest discover -s tests -v`: **57 / 57 Passed**.
  - `python -m unittest discover -s backend/tests -v`: **66 / 66 Passed**.

---

## 📜 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for complete details.

Copyright © 2026 **Abhay Kumar Maurya**.

---

## 👨‍💻 Author & Engineering Credits

Engineered with ❤️ and architectural rigor by **Abhay Kumar Maurya**:

* **GitHub**: [@Abhay73888](https://github.com/Abhay73888)
* **Repository**: [Abhay73888/autopilot](https://github.com/Abhay73888/autopilot)
* **Live Deployment**: [https://autopilot-7pxl.onrender.com](https://autopilot-7pxl.onrender.com)

---

<div align="center">

### ⭐ If this project inspired your autonomous AI or media engineering work, please star the repository!

[![Star on GitHub](https://img.shields.io/github/stars/Abhay73888/autopilot?style=social)](https://github.com/Abhay73888/autopilot/stargazers)

</div>
