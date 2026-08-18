# AWS Distributed Infrastructure Monitoring Plane & Request Visualizer

An interactive, full-stack cloud architecture visualization plane built to demonstrate advanced **SAA-C03 (AWS Certified Solutions Architect – Associate)** tier engineering design patterns. This platform acts as a decentralized monitoring system, allowing users to dynamically trigger live infrastructure health inspections while tracing real-time request trajectory animations across modern serverless boundaries.

---

## 🏛️ System Architecture

[ Users / Browsers ]│ (HTTPS)▼┌──────────────────────┐│  S3 Static Website   ││ (Frontend React App) │└──────────────────────┘│(REST Actions travel via JavaScript)│▼┌──────────────────────┐│  Amazon API Gateway  │ (Regional Proxy Route)└──────────┬───────────┘│▼┌──────────────────────┐│      AWS Lambda      │ (Serverless Orchestrator)│  (Python Boto3 SDK)  │└────┬───┬───┬───┬─────┘┌──────────────────────────┘   │   │   │     └────────────────────────┐▼                              ▼   │   ▼                              ▼┌────────────────────┐        ┌──────────────┴───┐   ┌────────────────────┐  ┌────────────────────┐│  Amazon DynamoDB   │        │   Amazon EC2     │   │ Amazon Aurora RDS  │  │     AWS Lambda     ││ (24h TTL Log Table)│        │ (t2.micro Node)  │   │ (db.t3.micro DB)   │  │ (Self-Status Check)│└────────────────────┘        └──────────────────┘   └────────────────────┘  └────────────────────┘
## ⚡ Technical Stack Matrix

*   **Frontend User Interface:** React.js, TypeScript, Tailwind CSS, Lucide Vector Engines.
*   **API Management & Routing:** Amazon API Gateway (REST Framework, Proxy Integration).
*   **Compute & Logic Engine:** AWS Lambda (Python 3.12 Serverless Runtime Context Environment).
*   **Infrastructure Management SDK:** Boto3 (AWS Software Development Kit).
*   **State Persistence Ledger:** Amazon DynamoDB (NoSQL Data Tier with automated TTL scrubbing).
*   **Target Infrastructure Sub-systems:** Amazon EC2, Amazon Aurora PostgreSQL Serverless v2.

---

## 🛠️ Architectural Trade-Offs & SAA-C03 Realities

### 1. Zero-Ingress Data Tier Isolation
Rather than exposing target storage systems (**Amazon Aurora**) to the public internet by binding public IPv4 mapping paths, this project implements standard enterprise isolation zones. The data tier lives securely inside a private subnet layer. Inbound telemetry queries are conducted entirely over the AWS internal control plane using native **Boto3 SDK abstractions**, neutralizing standard perimeter network attack paths.

### 2. Stateless Core Compute Orchestration
The central compute runtime (**AWS Lambda**) is designed to be entirely stateless. External resource clients are instantiated inside the global environment scope to maximize execution context container caching across consecutive concurrent executions, significantly dropping initialization cold-start overhead penalties.

### 3. Decoupled Storage Auditing & Automated TTL Scrubbing
Every metric diagnostic interaction triggers a write stream update transaction to **Amazon DynamoDB**. To shield the database layer from data bloat costs, **Time to Live (TTL)** automation parameters are attached to each ledger object token. AWS automatically scrubs record fields exactly 24 hours after execution, keeping storage thin and highly optimized.

### 4. Least-Privilege IAM Boundary Control
The backend functions run under strict administrative perimeters. Instead of assigning wildcard `*` permissions, fine-grained **IAM execution policies** isolate specific read tasks (`ec2:DescribeInstances`, `rds:DescribeDBClusters`), enforcing strict boundary protection principles.

---

## 🚀 Local Installation & Configuration Setup

### Prerequisites
Ensure your local machine has [Node.js (v18+)](https://nodejs.org) and the [AWS CLI](https://amazon.com) installed and configured before compiling assets.

### 1. Clone & Install Core Frontend Dependencies
```bash
git clone https://github.com
cd YOUR_REPOSITORY_NAME
npm install
```

### 2. Bind Active AWS API Gateway Enclaves
Open `src/App.tsx` and assign your live production endpoint reference URL inside the configuration settings.

### 3. Initialize Local Development Environment
```bash
npm start
```
Your local system environment will mount the visual rendering interface cleanly on **`http://localhost:3000`**.

---

## 📂 Repository Structure

```text
├── backend/
│   └── lambda_function.py      # Core Serverless Python Backend Handler Engine
├── src/
│   ├── App.tsx                 # Full Responsive Dynamic Dashboard Interface
│   ├── index.tsx               # App Root Entry Mapping
│   └── index.css               # Global Styling Configurations
├── package.json                # Project Dependencies & Task Configurations
└── README.md                   # Systems Engineering Documentation
```