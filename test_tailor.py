from tailor import tailor_resume_to_job

job = """
Backend Developer at TechCorp

Requirements:
- 3+ years Python experience
- AWS services (EC2, S3, Lambda, RDS)
- REST API design and development
- CI/CD pipelines (Jenkins, GitHub Actions)
- PostgreSQL or MySQL
- Docker and Kubernetes
- Agile/Scrum methodology

Nice to have:
- Microservices architecture
- Message queues (RabbitMQ, Kafka)
- Monitoring tools (Splunk, Datadog)
"""

result = tailor_resume_to_job(job)
print(result)