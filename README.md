# AetherGuild Backend (FastAPI)

REST API powering AetherGuild, an RPG-gamified freelancing platform built for tech developers and clients in Nigeria. This service handles user authentication, automated skill assessments, guild ranking and XP calculations, quest (project) management, and milestone workflows.

## Features

- User & Profile Management: Registration, role-based access (Adventurer / Client), and guild profile endpoints.
- Automated Assessment Engine: Evaluates incoming developer submissions and assigns initial guild ranks.
- RPG Ranking & XP System: Tracks experience points, quest completions, and tier progression.
- Quest Board API: Create, filter, accept, and manage client project briefs with rank requirements.
- Milestone Tracking: Structured submission, review, and completion endpoints for active quests.
- Interactive API Docs: Auto-generated Swagger UI and ReDoc via FastAPI.

## Tech Stack

- Framework: FastAPI
- Language: Python 3.10+
- Database & Auth: PostgreSQL / Supabase
- ORM / Validation: SQLAlchemy (or SQLModel) & Pydantic
- Server: Uvicorn
- Deployment: Docker / [Render / Railway / Fly.io]

## Project Structure

backend/
├── app/
│   ├── agents/            # AI Agents handling tasks (guildMaster, questMaster)
│   ├── routes/            # Route handlers (auth, contract, quests, notification, payment, users)
│   ├── database/          # Database session and connection setup
│   ├── task/              # Tasks to be handled by AI Agent
│   ├── tools/             # Tools to be used by the agents
│   ├── utils/             # Business logic (assessment scoring, XP/rank calculation)
│   └── main.py            # FastAPI app entry point
├── tests/                 # Unit and integration tests
├── .env                   # Environment variable template
└── README.md

## Getting Started

### Prerequisites

- Python 3.10+
- pip / virtualenv
- PostgreSQL or a Supabase project
- Git

### Installation

1. Clone the repository and navigate to the backend directory:
   git clone https://github.com/Ghost-cyber27/aetherguild.git
   cd aetherguild/backend

2. Create and activate a virtual environment:
   python -m venv venv
   source venv/bin/activate        # Linux/macOS
   venv\Scripts\activate           # Windows

3. Install dependencies:
   pip install -r requirements.txt

4. Set up environment variables:
   cp .env.example .env
   Open .env and fill in your database credentials and secret keys.

### Running Locally

Start the development server with auto-reload:
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

Once running, access the interactive documentation at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Health Check: http://localhost:8000/health

## Environment Variables

Configure these in your .env file:

- APP_ENV=development
- DATABASE_URL=postgresql://user:password@localhost:5432/aetherguild
- SUPABASE_URL=your_supabase_url
- SUPABASE_KEY=your_supabase_service_or_anon_key
- JWT_SECRET=your_secret_key
- CORS_ORIGINS=http://localhost:3000

## Core API Endpoints (v1)

- GET    /health                        Check API status
- POST   /api/v1/auth/register          Register a new developer or client
- POST   /api/v1/auth/login             Authenticate and retrieve token
- GET    /api/v1/users/me               Get current authenticated user profile
- POST   /api/v1/assessments/submit     Submit onboarding skill assessment
- GET    /api/v1/ranks/{user_id}        Fetch guild rank, tier, and XP
- GET    /api/v1/quests                 List available quests (supports rank filters)
- POST   /api/v1/quests                 Create a new client quest
- POST   /api/v1/quests/{id}/accept     Accept a quest as a developer
- PATCH  /api/v1/quests/{id}/milestones Update milestone status

## Running with Docker

Build the image:
   docker build -t aetherguild-backend .

Run the container:
   docker run -p 8000:8000 --env-file .env aetherguild-backend

## Testing

Run the test suite with pytest:
   pytest

## Roadmap

- [x] Core FastAPI setup and health checks
- [x] Initial onboarding assessment endpoints
- [ ] Full quest creation, bidding, and escrow integration
- [ ] Automated rank recalculation and seasonal leaderboards
- [ ] Comprehensive pytest coverage and CI pipeline

## License

[MIT / Proprietary - specify your license here]

## Author

Isaac Nache Lekwot (Ghost-cyber27)
DivisionOne
