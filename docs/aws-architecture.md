# CloudPilot AWS Architecture (Design Only)

**Status:** Proposed learning design. No AWS resources have been created.

## Scope and assumptions

CloudPilot accepts an application brief, stores it, optionally retrieves local or curated reference
material, and returns an architecture recommendation. The repository currently contains a local
browser interface, an API, a PostgreSQL data model, and an offline demonstration provider.
Authentication, production document ingestion, and AWS deployment are not implemented yet.

This design assumes a small portfolio workload. Peak concurrent users, availability target, data
retention, and production security requirements still need to be agreed. Do not treat this sketch as
a production-ready or cost-validated design.

## Proposed request path

```mermaid
flowchart LR
    U[Browser UI or API client] -->|HTTPS| ALB[Application Load Balancer]
    ALB --> API[CloudPilot API<br/>ECS on Fargate]
    API --> DB[(Amazon RDS for PostgreSQL<br/>private database subnets)]
    API --> S3[(Private Amazon S3 bucket<br/>reference documents)]
    API -->|after explicit user consent| BR[Amazon Bedrock Runtime<br/>Converse API]
    CDK[AWS CDK in Python] -. defines .-> ALB
    CDK -. defines .-> API
    CDK -. defines .-> DB
    CDK -. defines .-> S3
```

1. A client reaches the API over HTTPS through an Application Load Balancer. ECS services on
   Fargate support Application Load Balancers for HTTP/HTTPS routing.
2. The API runs as a containerized ECS service on Fargate. Fargate runs ECS tasks without the
   project managing EC2 hosts.
3. The API reads and writes architecture requests and recommendations in RDS for PostgreSQL.
   Keep the database private so it is reachable from the application network, not directly from
   the public internet.
4. Reference documents can live in a private S3 bucket. The current local keyword search is only a
   learning placeholder; a production retrieval design needs an ingestion, indexing, and citation
   plan.
5. Only after explicit consent, the API can call Bedrock Runtime using the Converse API. The task
   role should have only the model invocation permissions the application needs.

## Security and privacy decisions

- Use separate security groups so the load balancer can reach the API and the API can reach the
  database. Do not give the database a public route.
- Give the ECS task a role for AWS API access. Do not put long-lived AWS keys in the container or
  source files. Separate the task execution role (used by ECS/Fargate for image pulls, logs, and
  startup secrets) from the task role (used by application code to read permitted S3 objects and
  invoke the selected Bedrock model). Keep both roles limited to the actions and resources each
  needs. Store database credentials in a managed secret.
- Keep S3 Block Public Access enabled for reference documents. Grant the API task only the bucket
  actions it needs.
- Keep Bedrock consent explicit. Send only the brief fields needed for a recommendation. Bedrock
  Converse requests require `bedrock:InvokeModel`; scope that permission to the intended model
  resources when configuring AWS access.
- If model invocation logging is enabled, choose access and retention controls carefully because
  invocation logs can include request and response content.
- The public API will need authentication and request controls before real users or private briefs
  use it. Swagger is a development aid, not a production user interface.

## Availability, operations, and cost questions

- Define the availability target before choosing single-AZ or multi-AZ database and application
  settings. More redundancy improves resilience but adds cost and operational complexity.
- Use the existing `/health/live` and `/health/ready` endpoints as inputs to container health and
  service monitoring design.
- Plan logs, metrics, alarms, database backups, restore procedures, and retention before launch.
- A private Fargate service still needs network paths to pull its image and reach AWS APIs. Compare
  NAT egress with the required VPC endpoints; both the network design and its charges need review.
- Cost drivers include load balancing, Fargate CPU and memory time, RDS compute and storage,
  backups, S3 storage and requests, Bedrock model usage, logging, and network egress or endpoints.
  This document contains no price estimate. Use current AWS pricing tools and the expected workload
  before deploying.

## Monitoring and logs

- Use Amazon CloudWatch for application logs, service metrics, dashboards, and alarms.
- Start with API request counts, error counts, response latency, and a request ID that connects
  related application log entries.
- Watch ALB request and target error counts and whether targets are healthy. Watch ECS task health
  and CPU and memory use. Watch RDS CPU, free storage, and database connections.
- Create a small set of alarms for sustained API errors, no healthy API targets, and database
  capacity concerns. Choose thresholds after observing the workload rather than guessing them.
- Do not write full user briefs, prompts, or model responses to application logs by default. Log
  request IDs, route, status, duration, and sanitized error details; set retention and access
  controls for any logs that might contain sensitive content.
- Review the cost and detail level of optional monitoring features before enabling them.

## Free learning path

Keep the running demo on the laptop with Docker Compose, FastAPI, PostgreSQL, local notes, and the
offline response provider. The AWS diagram above is for design practice only. AWS CDK can describe
infrastructure as code, but bootstrapping or deploying it interacts with an AWS account and can
create billable resources. Do not deploy this design as part of the free local exercise.

## AWS references

- [AWS Fargate for Amazon ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html)
- [ECS service load balancing](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service-load-balancing.html)
- [RDS private and public access](https://docs.aws.amazon.com/AmazonRDS/latest/gettingstartedguide/security-public-private.html)
- [Amazon S3 object storage](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html)
- [S3 Block Public Access](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html)
- [Bedrock Converse API](https://docs.aws.amazon.com/bedrock/latest/userguide/conversation-inference.html)
- [Bedrock inference permissions](https://docs.aws.amazon.com/bedrock/latest/userguide/inference.html)
- [Bedrock VPC interface endpoints](https://docs.aws.amazon.com/bedrock/latest/userguide/vpc-interface-endpoints.html)
- [Secrets Manager integration with ECS](https://docs.aws.amazon.com/secretsmanager/latest/userguide/integrating_how-services-use-secrets_ecs-sc.html)
- [AWS CDK with Python](https://docs.aws.amazon.com/cdk/v2/guide/work-with-cdk-python.html)
- [Monitoring Amazon ECS with CloudWatch](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/cloudwatch-metrics.html)
- [Monitoring Amazon RDS metrics with CloudWatch](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/monitoring-cloudwatch.html)
- [Application Load Balancer CloudWatch metrics](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-cloudwatch-metrics.html)
- [CloudWatch alarms](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch_Alarms.html)
