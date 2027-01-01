# SubTrack – Development Roadmap

This roadmap defines the ten development phases for SubTrack.

Development follows a spec-driven workflow. Each phase must have an approved specification, implementation plan and validation checklist before implementation begins.

A phase is considered complete only after its functionality has been implemented, tested, reviewed by the human developer and merged through a pull request.

---

## Phase 1 – Project Foundation and Skeleton

**Goal:** Establish the initial project structure and development environment.

Planned work:
- Set up the React frontend with TypeScript and Vite.
- Set up the FastAPI backend.
- Set up a local PostgreSQL database using Docker Compose.
- Connect the backend to PostgreSQL and verify the connection.
- Establish communication between frontend and backend.
- Configure environment variables and example environment files.
- Establish the initial Git workflow.
- Add a basic health-check endpoint covering the backend and the database.
- Configure the initial testing environment.
- Create the initial README with local setup instructions.

**Completion criteria:**
- Frontend and backend start successfully.
- Frontend can communicate with backend.
- Backend can connect to the local PostgreSQL database.
- Health-check endpoint reports backend and database availability.
- Initial backend tests pass.
- Project structure and setup instructions are documented.

Status: ✅ Complete

---

## Phase 2 – Database Design and Implementation

**Goal:** Design and implement the application's relational database.

Planned work:
- Design the PostgreSQL schema.
- Identify entities and relationships.
- Implement at least five application tables, including users.
- Include at least one one-to-many relationship.
- Include at least one many-to-many relationship.
- Configure SQLAlchemy models.
- Configure Alembic migrations.
- Add database constraints and indexes where appropriate.
- Test database operations and relationships.

**Completion criteria:**
- Database schema is implemented.
- Required tables and relationships exist.
- Migrations can create and update the schema.
- Database tests pass.

Status: ✅ Complete

---

## Phase 3 – Authentication and Authorization

**Goal:** Implement secure individual user accounts.

Planned work:
- User registration.
- User login.
- User logout.
- Secure password hashing.
- Authentication token or session handling.
- Protected API endpoints.
- Protected frontend routes.
- Simple registration and login pages.
- User-specific data access.
- Authentication and authorization tests.

**Completion criteria:**
- Users can register, log in and log out.
- Passwords are never stored in plain text.
- Protected resources require authentication.
- Users cannot access another user's private data.
- Authentication tests pass.

Status: ✅ Complete

---

## Phase 4 – Core Backend and Subscription Management

**Goal:** Implement the main backend functionality.

Planned work:
- Define subscription data models and business rules.
- Implement subscription creation, retrieval, updating and deletion.
- Implement category management.
- Implement subscription status management.
- Validate API inputs.
- Add user-specific authorization.
- Use the current-user check from Phase 3 for every subscription and category query.
- Prove with tests that one user cannot access another user's records.
- Implement relevant spending calculations.
- Write backend unit tests.

**Completion criteria:**
- Main entities support CRUD operations.
- API endpoints work correctly.
- Input validation and authorization are enforced.
- Backend tests pass.

Status: In progress

---

## Phase 5 – Core Frontend and User Interface

**Goal:** Build the React interface and connect it to the backend.

Planned work:
- Complete the design of the registration and login pages.
- Implement the main dashboard.
- Implement subscription list and details.
- Implement subscription creation and editing forms.
- Implement category management.
- Display monthly and yearly spending summaries.
- Implement upcoming renewal views.
- Add loading, empty and error states.
- Validate frontend and backend integration.

**Completion criteria:**
- Users can manage subscriptions through the interface.
- Frontend communicates correctly with the API.
- Protected pages work correctly.
- Main application workflows have been manually tested.

Status: Not started

---

## Phase 6 – Automation with n8n

**Goal:** Implement an automated workflow connected to SubTrack.

Planned work:
- Add endpoints and a page for reminder preferences.
- Configure n8n.
- Design a subscription reminder workflow.
- Identify upcoming renewals.
- Trigger reminders according to user preferences.
- Send notification emails.
- Track reminder status to prevent duplicate notifications.
- Test the workflow and its integration with the application.
- Export the workflow into the repository.

**Completion criteria:**
- At least one n8n workflow works.
- Workflow communicates with the application.
- Notifications are triggered correctly.
- Workflow export is included in the repository.
- Relevant backend tests pass.

Status: Not started

---

## Phase 7 – MCP Server Integration

**Goal:** Allow an external AI agent to interact with SubTrack through MCP tools.

Planned work:
- Implement an MCP server.
- Provide at least three useful tools.
- Include at least one write operation.
- Implement appropriate validation and authorization.
- Connect the MCP server to an agent such as Claude Code or Claude Desktop.
- Demonstrate working read and write operations.
- Document the connection process.

**Completion criteria:**
- MCP server starts successfully.
- At least three tools are available.
- At least one write operation works.
- MCP tools interact with real application data.
- MCP integration is demonstrated from an external agent.
- Relevant tests pass.

Status: Not started

---

## Phase 8 – Retrieval-Augmented Generation (RAG)

**Goal:** Implement a question-answering feature grounded in application data or documents.

Planned work:
- Identify suitable subscription-related data and documents for retrieval.
- Design the retrieval approach.
- Implement document or data retrieval.
- Integrate an AI model for answer generation.
- Ground responses in retrieved information.
- Display sources supporting each answer.
- Handle questions with insufficient supporting information.
- Test retrieval accuracy and source attribution.

**Completion criteria:**
- Users can ask questions through the application.
- Answers use retrieved application data or documents.
- Responses display their sources.
- Unsupported answers are handled appropriately.
- RAG functionality is tested.

Status: Not started

---

## Phase 9 – Deployment and CI/CD

**Goal:** Deploy SubTrack and automate testing and deployment.

Planned work:
- Select appropriate hosting services.
- Configure production PostgreSQL.
- Define infrastructure using Terraform.
- Configure production environment variables and secrets.
- Implement and test a limit on login attempts before public deployment.
- Send the session cookie only over HTTPS.
- Make the frontend and API reachable under one website.
- Deploy frontend and backend.
- Configure GitHub Actions.
- Run tests on every pull request.
- Deploy every merge into main.
- Implement and verify a production health check.
- Document deployment procedures.

**Completion criteria:**
- Application is accessible through a public URL.
- Infrastructure is defined using Terraform.
- No secrets are committed to Git.
- CI tests run on every pull request.
- Merging into main triggers deployment.
- Production health check works.

Status: Not started

---

## Phase 10 – Final Polish and Documentation

**Goal:** Verify the complete application and prepare the final submission.

Planned work:
- Review all assignment requirements.
- Fix remaining bugs.
- Improve error handling and user experience.
- Review security and data isolation.
- Verify all tests and CI workflows.
- Verify n8n integration.
- Verify MCP integration.
- Verify RAG responses and source attribution.
- Review deployment and infrastructure.
- Complete README documentation.
- Prepare a final project demonstration.

**Completion criteria:**
- All required assignment criteria are satisfied.
- Main application workflows work correctly.
- All relevant tests pass.
- All integrations are demonstrated.
- Documentation is complete.
- Final application is accessible.

Status: Not started

---

## Overall Progress

| Phase | Status |
|---|---|
| 1. Project Foundation | ✅ Complete |
| 2. Database | ✅ Complete |
| 3. Authentication | ✅ Complete |
| 4. Core Backend | In progress |
| 5. Core Frontend | Not started |
| 6. n8n Automation | Not started |
| 7. MCP | Not started |
| 8. RAG | Not started |
| 9. Deployment | Not started |
| 10. Final Polish | Not started |

**Project rule:** Do not begin a new phase until the previous phase has been reviewed, tested and merged through its pull request.