# AWS Distributed Infrastructure Monitoring & Request Visualizer

An interactive cloud architecture demo that lets a user trigger live
infrastructure health checks and watch requests move across a serverless
AWS backend in real time.

## What I built vs. what I used

To be upfront about authorship: the application code — the React frontend
and the Python Lambda handler — was AI-generated and adapted, not written
by me from scratch. My own work on this project was the AWS side:
provisioning and wiring together the services, writing the IAM policies,
isolating the data tier in a private subnet, and configuring the DynamoDB
TTL logging. I can walk through and explain every infrastructure decision
below; I'd point to this section first if asked about the frontend or
Lambda code specifically.

## System Architecture

```
[ Users / Browsers ]
        │ (HTTPS)
        ▼
┌──────────────────────┐
│ S3 Static Website     │
│ (Frontend React App)  │
└──────────┬────────────┘
           │ (REST calls via JavaScript)
           ▼
┌──────────────────────┐
│ Amazon API Gateway     │  (Regional REST proxy)
└──────────┬────────────┘
           ▼
┌──────────────────────┐
│ AWS Lambda             │  (Python, Boto3)
└───┬───┬───┬───┬────────┘
    │   │   │   └─────────────────────┐
    ▼   ▼   ▼                         ▼
┌─────────┐ ┌────────┐ ┌───────────┐ ┌────────────┐
│ DynamoDB │ │ EC2     │ │ Aurora RDS │ │ Lambda      │
│ (24h TTL │ │(t2.micro)│ │(db.t3.micro)│ │(status check)│
│ log table)│ │         │ │            │ │            │
└─────────┘ └────────┘ └───────────┘ └────────────┘
```

## Tech stack

- **Frontend:** React, TypeScript, Tailwind CSS (AI-generated, adapted by me)
- **API layer:** Amazon API Gateway (REST, proxy integration)
- **Compute:** AWS Lambda, Python 3.12, Boto3 (AI-generated, adapted by me)
- **Storage:** DynamoDB (request logs, 24h TTL), Aurora RDS (target database)
- **Target infrastructure monitored:** EC2, Aurora

## Infrastructure decisions I made and can explain

**Private subnet for the data tier.** Aurora has no public IP. All queries
to it run inside AWS's internal network via Boto3, rather than exposing the
database to the internet — removing an entire class of external attack
surface.

**Stateless Lambda.** AWS SDK clients are created outside the handler
function, in the global scope, so they're reused across warm invocations
instead of being recreated on every call — this reduces cold-start
overhead.

**TTL-based log cleanup.** Every health-check request writes an entry to
DynamoDB with a 24-hour TTL attribute. AWS automatically deletes expired
entries, so the log table never grows unbounded and storage cost stays
predictable.

**Least-privilege IAM.** The Lambda's execution role is scoped to specific
read-only actions (`ec2:DescribeInstances`, `rds:DescribeDBClusters`)
rather than a wildcard policy — it can check status, and nothing else.

## Local setup

**Prerequisites:** Node.js (v18+) and the AWS CLI installed and configured.

1. Clone the repo:
   ```
   git clone https://github.com/harsh710969/aws-architecture-visualizer.git
   cd aws-architecture-visualizer
   npm install
   ```
   *(Replace the URL above with this repo's real address before sharing
   this file with anyone — a placeholder link here is the first thing that
   makes a reviewer doubt whether the project was actually run and tested.)*

2. Open `src/App.tsx` and set your deployed API Gateway endpoint URL.

3. Start the frontend locally:
   ```
   npm start
   ```
   The app runs at `http://localhost:3000`.

## Repository structure

```
├── backend/
│   └── lambda_function.py   # Lambda handler (AI-generated, adapted)
├── src/
│   ├── App.tsx              # Main dashboard UI (AI-generated, adapted)
│   ├── index.tsx            # App entry point
│   └── index.css            # Styles
├── package.json
└── README.md
```

## What I'd do differently for production

- Move Terraform-based provisioning in place of manual console setup (in
  progress — see my other repos).
- Use ECR + ECS/EKS instead of a single EC2 instance for the target
  compute layer.
- Replace the plain HTTP frontend hosting with HTTPS via CloudFront + ACM.
- Move any secrets into AWS Secrets Manager instead of environment
  variables in the frontend config.
