# SubTrack – Project Description

## 1. Overview

SubTrack is a web application that helps individuals manage and monitor their recurring subscriptions in one place. It provides a clear overview of active subscriptions, upcoming renewal dates, recurring expenses and overall subscription spending.

The application aims to help users understand where their money goes, avoid forgetting upcoming payments and make informed decisions about their recurring expenses.

## 2. Target Users

SubTrack is designed for individual users who subscribe to digital services and other recurring products.

Each user has a private account and can manage only their own subscriptions and associated information. Shared accounts and subscription groups are outside the initial project scope.

## 3. Core Features

### 3.1 User Authentication
- User registration and login.
- Secure password storage using hashing.
- Logout functionality.
- Protected pages and API endpoints.
- Each user can access only their own data.

### 3.2 Subscription Management
- Manually add subscriptions.
- View subscription details.
- Edit existing subscriptions.
- Delete subscriptions.
- Track service name, category, price, currency, billing cycle, next renewal date, status and optional notes.

### 3.3 Dashboard
- Display the number of active subscriptions.
- Show estimated monthly and yearly subscription spending.
- Highlight upcoming renewals.
- Provide an overview of recurring expenses.

### 3.4 Categories
- Organize subscriptions into categories.
- View spending grouped by category.

### 3.5 Renewal Calendar and Reminders
- Display upcoming subscription renewal dates.
- Notify users about approaching renewals.
- Allow users to configure reminder preferences.

### 3.6 Spending Analytics
- Display monthly and yearly spending summaries.
- Show spending distribution across categories.
- Help users identify their largest recurring expenses.

## 4. AI-Related Features

### 4.1 MCP Integration

SubTrack will provide an MCP server exposing tools that allow an AI agent to interact with application data.

The tools will support operations such as retrieving subscriptions, calculating spending summaries and updating subscription information. At least one tool will support a write operation.

### 4.2 Retrieval-Augmented Generation (RAG)

The application will include an AI-powered question-answering feature grounded in the user's available subscription data and uploaded documents.

Users will be able to ask questions and receive answers based on retrieved information. Responses must display their supporting sources and should not present unsupported information as fact.

## 5. Automation

The application will integrate with n8n to automate at least one workflow.

The initial workflow will focus on checking upcoming subscription renewals and sending notifications to users when reminders are due.

## 6. Technology Stack

- **Frontend:** React with TypeScript, built with Vite
- **Backend:** Python with FastAPI
- **Database:** PostgreSQL, accessed through SQLAlchemy with Alembic migrations
- **Local database environment:** Docker Compose
- **Automation:** n8n
- **AI integration:** MCP and RAG
- **Infrastructure:** Terraform
- **Version control and CI/CD:** GitHub and GitHub Actions

## 7. Project Scope and Limitations

The initial version will focus on individual subscription management.

The following are explicitly outside the initial scope:
- Automatic subscription cancellation.
- Direct integration with banks or payment providers.
- Automatic verification of actual bank charges.
- Shared subscription groups.
- AI-assisted invoice import.

Subscriptions will be entered and maintained manually by users. Spending calculations will be based on the information users provide.

## 8. Project Objective

The objective is to develop a functional, secure and maintainable subscription-management application while applying spec-driven development principles and using AI tools as development assistants under human supervision.