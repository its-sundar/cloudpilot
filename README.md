# CloudPilot — AI Cloud Architecture Copilot

CloudPilot helps a user turn an application idea into a grounded AWS architecture recommendation. The project is being built step by step as a learning and portfolio project.

## Current stage

**Stage 1: project foundation.** The initial stack is Python + FastAPI, PostgreSQL for application data, and Docker Compose for local development. The planned AWS path is Amazon ECS on Fargate, Amazon RDS for PostgreSQL, Amazon Bedrock, Amazon S3, and AWS CDK in Python.

These AWS services are planned, not deployed. We will add them only after the local application and database are working.

## Project structure

```text
cloudpilot/
├── app/                 # FastAPI application
├── docs/                # Architecture and decisions
├── infra/               # AWS CDK infrastructure (later stage)
├── migrations/          # Database schema migrations
├── scripts/             # Setup and maintenance helpers
├── .env.example         # Local configuration template
├── compose.yaml         # Local PostgreSQL service
└── pyproject.toml       # Python project configuration
```

## Start the local database

1. Install Docker Desktop and start it.
2. Copy `.env.example` to `.env` and replace the development-only password.
3. Run `docker compose up -d db` from this folder.
4. Check readiness with `docker compose ps`.

The database is for local development. Do not use the example credentials in a deployed environment.

## Generate a free local demonstration recommendation

The default `RECOMMENDATION_MODE=local` returns a fixed educational example without calling an
AI model or AWS service. It is useful for trying the complete API flow at no AWS usage cost. The
response is not personalized AI output and should not be treated as a validated production design.
The demo also retrieves up to two matching sections from `docs/local-architecture-notes.md` using
simple word matching and includes their file headings as citations. This illustrates retrieval
without embeddings, an external knowledge service, or AWS; it is not semantic search.

## Use the local browser interface

With Docker Desktop running and the database started, run database migrations and start the API:

```powershell
.\.venv\Scripts\python.exe -m alembic -c migrations.ini upgrade head
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/` in your browser. The page saves a brief and generates the local demo
recommendation. It uses the local API and PostgreSQL database; it does not call AWS.

To use Amazon Bedrock later, set `RECOMMENDATION_MODE=bedrock` in `.env`, configure AWS access,
and set `allow_external_processing` to `true` in the recommendation request. Bedrock usage may
incur charges.

## Build stages

1. Project foundation and local PostgreSQL.
2. FastAPI service and database connection.
3. Architecture brief API and relational data model.
4. Amazon Bedrock model integration.
5. Document retrieval, citations, and grounded answers.
6. Evaluation, security, and observability.
7. AWS CDK deployment and portfolio documentation.
