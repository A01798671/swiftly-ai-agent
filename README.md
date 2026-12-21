# Swiftly — Agentic AI Customer Support Triage

<p align="center">
  <img src="triage_frontend/public/swiftly_nobg.svg" alt="Swiftly" width="180"/>
</p>

<p align="center">
  An intelligent customer support triage system powered by Agentic AI,
  Large Language Models, Retrieval-Augmented Generation,
  and Oracle Cloud Infrastructure.
</p>

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Oracle Cloud](https://img.shields.io/badge/Oracle_Cloud-F80000)
![React](https://img.shields.io/badge/React-20232A?logo=react&logoColor=61DAFB)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![Agentic AI](https://img.shields.io/badge/Agentic_AI-7C3AED)
![RAG](https://img.shields.io/badge/RAG-0D9488)

## Overview

Swiftly is an AI-powered customer support triage system developed
during the IADS Agentic AI Hackathon 2026 in the United Kingdom.

The project combines Large Language Models (LLMs),
Retrieval-Augmented Generation (RAG), modular AI orchestration,
and Oracle Cloud Infrastructure (OCI) to automate the processing
of customer support requests.

Swiftly transforms unstructured customer messages into structured
triage reports, identifying customer intent, assessing urgency,
retrieving relevant knowledge, assigning tickets to the appropriate
department, and generating suggested customer responses.

The system was designed with modularity, reliability, and
extensibility in mind, allowing individual AI components to be
independently developed and integrated into a unified workflow.

## Problem Statement

Customer support teams frequently receive large volumes of
unstructured requests that require manual classification,
prioritisation, and routing.

Traditional ticket management processes can introduce several
operational challenges:

- Slow response times.
- Inconsistent ticket classification.
- Incorrect prioritisation of urgent requests.
- Inefficient assignment of tickets to support departments.
- Repetitive manual work.
- Difficulty accessing relevant organisational knowledge.

Swiftly addresses these challenges by introducing an intelligent
triage layer capable of transforming incoming requests into
structured and actionable information for customer support teams.

## Project Objectives

The main objective was to design and develop an AI-driven system
capable of automating the customer support triage process.

The specific objectives were:

- Automatically identify customer intent.
- Detect urgency and assign priority scores.
- Retrieve contextual information from a knowledge base.
- Route tickets to the appropriate support department.
- Determine suitable Service Level Agreement (SLA) targets.
- Generate ticket summaries and suggested customer responses.
- Integrate AI capabilities through Oracle Cloud Infrastructure.
- Design a modular and extensible AI orchestration architecture.

## System Architecture

Swiftly follows a modular architecture that separates the user
interface, API layer, AI orchestration logic, knowledge retrieval,
and cloud-based AI integrations.

The central orchestration layer coordinates specialised tools
through a structured, sequential workflow.

```mermaid
flowchart TD
    A[Customer Support Request] --> B[React Frontend]
    B --> C[FastAPI Backend]
    C --> D[AI Agent Orchestrator]

    subgraph Agentic Workflow
        D --> E[Intent Classification]
        E --> F[Urgency Detection]
        F --> G[Knowledge Retrieval]
        G --> H[Department and SLA Routing]
        H --> I[LLM Report Generation]
    end

    subgraph Oracle Cloud Infrastructure
        J[OCI Generative AI]
        K[Oracle Database]
    end

    E -.-> J
    I -.-> J
    G <-.-> K

    I --> L[Structured Triage Report]
    L --> M[Results Dashboard]
```

The architecture supports configurable integrations, allowing
cloud-based AI services to be replaced with local mock tools
when running the demonstration without external infrastructure.

## Oracle Cloud Infrastructure Integration

Oracle Cloud Infrastructure was a central component of the
original hackathon solution, providing the foundation for
cloud-based AI capabilities and knowledge retrieval.

### OCI Generative AI

The project includes integrations with OCI Generative AI to
support language-model-powered processing, including:

- Customer intent classification.
- Natural language understanding.
- Ticket summarisation.
- Context-aware response generation.

The integration uses the OCI Python SDK, allowing the application
to communicate with cloud-hosted generative AI models through
configurable authentication and inference endpoints.

### Oracle Database and Knowledge Retrieval

Oracle Database provides the foundation for the project's
knowledge retrieval integration.

Relevant support information can be retrieved to provide additional
context during ticket processing and response generation.

This approach combines organisational knowledge with generative
AI capabilities, rather than relying exclusively on the
information contained within a language model.

### Cloud Deployment Architecture

The original project also included containerised application
services and deployment automation designed for an OCI environment.

Docker and Docker Compose separate the frontend, backend,
and retrieval service, supporting independent development
and deployment of system components.

GitHub Actions provides a configurable deployment workflow.

Automatic cloud deployment has been disabled in the portfolio
version to prevent unintended infrastructure usage.

## Agentic AI Workflow

The system implements a modular agentic workflow consisting
of five specialised processing stages.

### 1. Intent Classification

Analyses the incoming customer request to identify its purpose,
category, and language.

### 2. Urgency Detection

Evaluates urgency signals within the request and assigns a
priority score to support ticket prioritisation.

### 3. Knowledge Retrieval

Retrieves relevant information from the knowledge base,
providing contextual information for subsequent stages.

### 4. Intelligent Routing

Determines the appropriate support department based on the
identified intent and urgency level.

The routing component also assigns a corresponding SLA target.

### 5. Report Generation

Combines the outputs of the previous stages into a structured
triage report containing:

- Customer intent.
- Detected language.
- Urgency level.
- Priority score.
- Assigned department.
- SLA target.
- Retrieved knowledge.
- Ticket summary.
- Suggested customer response.
- Confidence score.
- Processing status.

The workflow combines AI-powered components with deterministic
orchestration and routing logic, providing greater control
over the execution process.

## Retrieval-Augmented Generation (RAG)

Swiftly incorporates a retrieval component designed to provide
relevant organisational knowledge during customer ticket processing.

The retrieval workflow consists of:

1. Receiving the original customer request.
2. Searching for relevant support information.
3. Selecting relevant knowledge entries.
4. Passing retrieved context to the report generation component.
5. Producing contextualised summaries and suggested responses.

This approach is designed to improve response relevance and
reduce dependence on the language model's internal knowledge.

The effectiveness of the retrieval and generation components
requires further quantitative evaluation.

## Engineering Decisions

Several software and AI engineering principles guided the
development of Swiftly.

| Principle | Implementation |
|---|---|
| Modularity | Independent tools for classification, retrieval, routing, and report generation. |
| Structured Outputs | Consistent data contracts between processing components. |
| Fault Tolerance | Fallback mechanisms when individual tools fail. |
| Configurability | Feature flags and environment-based configuration. |
| Separation of Concerns | Independent frontend, API, orchestration, and retrieval services. |
| Containerisation | Docker-based application services. |
| Reproducibility | Documented configuration and local demonstration mode. |
| Security | Environment variables, restricted CORS configuration, and sensitive file exclusion. |

### Fault Tolerance

The orchestration layer implements error handling and fallback
mechanisms to prevent individual component failures from
interrupting the entire workflow.

Each processing stage produces a structured result, allowing
the system to continue processing when possible and communicate
whether the final result is successful, partial, or unsuccessful.

This design supports future improvements in system reliability
and observability.

## My Role — AI Architect

As an AI Architect within the hackathon team, my primary focus
was the design and integration of the AI system.

My contributions included:

- Designing the overall AI architecture.
- Developing the modular orchestration workflow.
- Defining interactions between specialised AI components.
- Designing structured data contracts for tool integration.
- Integrating classification, retrieval, routing, and report
  generation into a unified pipeline.
- Implementing error handling and fallback mechanisms.
- Collaborating with team members to deliver an integrated
  end-to-end solution.

The project provided practical experience in designing AI
architectures, integrating cloud services, and coordinating
multiple technical components within a collaborative
development environment.

## Application Demo

Swiftly provides an interactive interface for submitting
customer requests and visualising the resulting triage report.

### Ticket Submission

Users submit their information and a description of the issue
they are experiencing.

The request is then passed to the backend API for processing
through the orchestration pipeline.

![Ticket Submission](docs/images/ticket-submission.webp)

### Triage Results

Once processed, the system displays a structured report
containing the identified intent, urgency, priority score,
assigned department, relevant knowledge, SLA target,
and suggested customer response.

![Triage Results](docs/images/triage-results.webp)

> The screenshots demonstrate the local mock mode.
> Displayed confidence and priority scores are simulated outputs
> and should not be interpreted as independently validated
> AI model performance metrics.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Languages | Python, JavaScript |
| Artificial Intelligence | Agentic AI, Large Language Models, RAG |
| Cloud Infrastructure | Oracle Cloud Infrastructure |
| Generative AI | OCI Generative AI |
| Database | Oracle Database |
| Backend | FastAPI, Pydantic |
| Frontend | React, Streamlit |
| Containerisation | Docker, Docker Compose |
| DevOps | GitHub Actions |
| Version Control | Git, GitHub |

## Repository Structure

```text
swiftly-ai-agent/
│
├── triage_agent/
│   ├── app/
│   │   ├── agent.py
│   │   ├── Classifier.py
│   │   ├── LLM.py
│   │   ├── tools.py
│   │   ├── mock_tools.py
│   │   ├── schemas.py
│   │   ├── config.py
│   │   └── utils.py
│   ├── api.py
│   ├── rag_service.py
│   ├── ingest_csv.py
│   ├── streamlit_app.py
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── Dockerfile.rag
│   └── .env.example
│
├── triage_frontend/
│   ├── public/
│   ├── src/
│   ├── package.json
│   ├── Dockerfile
│   └── .env.example
│
├── docs/
│   └── images/
│       ├── ticket-submission.png
│       └── triage-results.png
│
├── .github/
│   └── workflows/
│
├── docker-compose.yml
├── .gitignore
└── README.md
```

## Running the Project Locally

This repository provides a standalone demonstration mode that
allows users to explore the system without requiring OCI
credentials, paid APIs, or cloud infrastructure.

### Prerequisites

- Docker
- Docker Compose
- Git

### Installation

Clone the repository and navigate to the project directory.

```bash
git clone <repository-url>
cd swiftly-ai-agent
```

Build and start the application services:

```bash
docker compose up --build
```

### Application Endpoints

| Service | URL |
|---|---|
| React Frontend | http://localhost:3000 |
| FastAPI Backend | http://localhost:8000 |
| API Documentation | http://localhost:8000/docs |
| RAG Service | http://localhost:8001 |

To stop the application:

```bash
docker compose down
```

### Local Mock Mode

Mock mode is enabled by default.

It allows users to explore the complete orchestration workflow
using simulated classification, retrieval, routing, and report
generation tools.

No cloud credentials or paid inference requests are required.

### OCI Integration Mode

The repository retains the integration logic for Oracle Cloud
Infrastructure and Oracle Database.

To configure real cloud services, users must provide their own
OCI credentials, inference configuration, database connection
settings, and any required service endpoints.

Configuration templates are available in the corresponding
`.env.example` files.

Real integrations can be activated through the relevant feature
flags.

Cloud resources and inference requests may incur costs when
this mode is enabled.

## Results

The project delivered an end-to-end hackathon prototype
demonstrating how AI orchestration can support the automation
of customer service triage workflows.

The implemented system demonstrates:

- Integration of specialised processing tools into a unified
  AI workflow.
- Structured classification and prioritisation of customer
  requests.
- Contextual knowledge retrieval.
- Department assignment and SLA determination.
- Automated generation of ticket summaries and suggested
  responses.
- Configurable integration with cloud-based AI services.
- A containerised architecture supporting local execution.

The portfolio version has been adapted to support local
demonstration without access to the original cloud environment.

Formal benchmarking of classification accuracy, retrieval
quality, response faithfulness, and operational improvements
remains outside the scope of the current release.

## Limitations and Future Improvements

Swiftly was developed as a hackathon prototype and is not
intended to be a production-ready customer support platform.

Potential future improvements include:

- Quantitative evaluation of intent classification.
- Retrieval quality benchmarking.
- LLM response evaluation and hallucination detection.
- Improved urgency classification and confidence calibration.
- Human-in-the-loop validation.
- Persistent ticket management.
- Authentication and role-based access control.
- Integration with enterprise customer support platforms.
- Advanced monitoring and observability.
- Expanded automated test coverage.
- Production-grade security and data privacy controls.

## Conclusion

Swiftly demonstrates how Agentic AI, Large Language Models,
Retrieval-Augmented Generation, and cloud infrastructure can
be combined to address real-world customer support challenges.

The project highlights the importance of modular AI architecture,
structured orchestration, contextual knowledge retrieval,
and reliable integration between independent system components.

Beyond the application itself, Swiftly represents practical
experience in AI system design, cloud integration, software
engineering, and collaborative technical development.

The architecture provides a foundation for further experimentation
and the development of more scalable and reliable AI-powered
customer support systems.

## Acknowledgements

Developed collaboratively during the IADS Agentic AI Hackathon
2026 in the United Kingdom.

This repository is maintained as a personal portfolio version
of the original team project, highlighting my contributions
to its AI architecture and orchestration while recognising
the collaborative nature of its development.

---

Developed by the Swiftly hackathon team.

**Alberto Cebreros — AI Architect**