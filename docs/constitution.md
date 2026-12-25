# SubTrack – Project Constitution

## 1. Project Purpose

SubTrack must be a functional, secure and maintainable subscription-management application that helps individual users track recurring expenses and manage subscription renewals.

Development must follow a spec-driven approach, with the human developer responsible for decisions and approval.

## 2. Technology Stack

The project will use the following technologies:

- Frontend: React with TypeScript, built with Vite
- Backend: Python with FastAPI
- Database: PostgreSQL
- Database access: SQLAlchemy (synchronous)
- Database migrations: Alembic
- Local database environment: Docker Compose
- Backend testing: pytest
- Package management: pip with venv (backend) and npm (frontend)
- Automation: n8n
- AI integration: MCP and RAG
- Infrastructure: Terraform
- Version control: Git and GitHub
- CI/CD: GitHub Actions

Any proposed change to the technology stack must be discussed and approved before implementation.

## 3. Architecture and Maintainability

- The frontend and backend must remain separate applications communicating through a documented API.
- Business logic must be separated from API route handlers.
- Database access must be organized and reusable.
- Code should be modular, readable and maintainable.
- Components and functions should have clear responsibilities.
- Avoid unnecessary complexity and premature optimization.

## 4. Security and Data Protection

- Passwords must never be stored in plain text.
- Passwords must be securely hashed.
- Authentication must protect private application resources.
- Users must only be able to access and modify their own data.
- All user input must be validated on the backend.
- Secrets and API keys must never be committed to Git.
- Uploaded documents and user data must be handled securely.

## 5. Database Principles

- PostgreSQL will be the primary database.
- The database must contain at least five application tables, including users.
- Relationships must include at least one one-to-many and one many-to-many relationship.
- Database schema changes must use migrations.
- Referential integrity and appropriate constraints must be maintained.
- RAG-only tables do not count toward the required five application tables.

## 6. Testing and Quality

- Every development phase must include meaningful backend unit tests.
- Tests must cover important business logic and relevant error cases.
- Tests must pass before changes are merged into the main branch.
- Input validation and authorization must be tested where relevant.
- Code must be reviewed before merging.

## 7. Spec-Driven Development

Each development phase must follow this process:

1. Define requirements and expected behavior.
2. Write a feature specification.
3. Review and approve the specification.
4. Create an implementation plan.
5. Implement the approved functionality.
6. Run tests and validate the result.
7. Review the changes.
8. Submit a pull request.
9. Merge only after approval and successful checks.

No major feature should be implemented without an approved specification.

## 8. Human-in-the-Loop Development

The human developer retains responsibility for the project.

AI development tools must:

- Explain proposed changes and important technical decisions.
- Follow the approved specifications and project architecture.
- Ask before changing project scope or major architectural decisions.
- Avoid implementing unrelated features.
- Explain unfamiliar code and dependencies.
- Never commit, push or merge changes without explicit approval.
- Report tests that fail instead of hiding or bypassing them.

AI-generated code must be reviewed and understood by the human developer.

## 9. Git and Collaboration

- The main branch must contain stable, working code.
- Each development phase must use a separate feature branch.
- Each phase must result in at least one merged pull request.
- Pull requests must describe changes and relevant tests.
- No direct implementation work should be performed on the main branch.
- At least ten pull requests must be merged during the project.

## 10. Deployment and Infrastructure

- The application must be deployed and accessible through a public URL.
- Infrastructure must be defined using Terraform.
- GitHub Actions must run tests on every pull request.
- Merging into main must trigger deployment.
- The deployed application must expose a health-check endpoint.
- Environment variables and secrets must be configured securely.

## 11. Scope Control

Development must prioritize the requirements of the university assignment and the approved project roadmap.

Optional features must not delay required functionality.

Changes to project scope must be documented and approved before implementation.

## 12. Documentation

Documentation must be maintained throughout development.

The final README must include:

- Project overview.
- Technology stack.
- Live application URL.
- Local installation and setup instructions.
- Instructions for running tests.
- MCP server connection instructions.

## 13. Definition of Done

A feature is considered complete only when:

- Its approved requirements are implemented.
- Input validation and relevant error handling are present.
- Relevant backend tests pass.
- The feature has been manually verified where appropriate.
- Documentation is updated when necessary.
- Changes have been reviewed and merged through a pull request.