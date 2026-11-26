# Architecture decisions

## ADR 0001: PostgreSQL for application data

- **Status:** Accepted for the project foundation
- **Decision:** Use PostgreSQL locally through Docker Compose. Keep the schema portable to Amazon RDS for PostgreSQL or Amazon Aurora PostgreSQL.
- **Why:** CloudPilot needs durable relational records for users, architecture requests, generated recommendations, citations, and feedback. PostgreSQL provides a straightforward local development path and a managed AWS deployment path.
- **Trade-off:** A local PostgreSQL container requires Docker. The deployed database will incur AWS charges and will need backups, access controls, and secret management.

## ADR 0002: Separate application data from knowledge documents

- **Status:** Accepted as a design constraint
- **Decision:** Store user and feedback records in PostgreSQL. Store source documents in object storage and use a retrieval layer for grounding answers.
- **Why:** Documents and relational application records have different access and lifecycle needs. Keeping them separate makes access policies and future scaling easier to reason about.
- **Trade-off:** The system has more than one data service and must keep document ingestion and metadata consistent.
