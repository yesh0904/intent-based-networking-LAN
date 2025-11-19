# Open Source OSS/BSS Prototype - Project 20

**Full End-to-End Telecom Service Orchestration & Assurance Platform**

## 🎯 Quick Start (For Graders - 20 Minute Demo)

```bash
# Clone and start the minimal demo
cd project-root
./demo/run_local_demo.sh
```

This will:
- Start all services via Docker Compose
- Create sample customer and service order
- Trigger ONAP orchestration (mock)
- Generate monitoring alarms
- Show real-time dashboard updates
- Run integration smoke tests

**Dashboard**: http://localhost:3000 (Grafana)  
**API Docs**: http://localhost:8080/api-docs

## 📋 System Requirements

### Minimal (Local Demo)
- 8 GB RAM, 4 vCPU
- Docker & Docker Compose
- 10 GB disk space

### Production (AWS)
- AWS Account with Terraform/CDK
- See `docs/setup_aws.md`

## 🏗️ Architecture Overview

```
Customer → Order Service → ONAP Mock → Service Deployment
                ↓                           ↓
         Billing Service              Monitoring (Prometheus)
                                            ↓
                                      Kafka (Alarms)
                                            ↓
                                      Alarm Manager
                                            ↓
                                    Assurance Engine
                                            ↓
                                    Dashboard (React)
```

## 📦 Project Structure

```
/infra/local/          - Docker Compose for local dev
/infra/aws/            - Terraform for AWS deployment
/services/             - Microservices (Go/Python/Node)
/frontend/dashboard/   - React dashboard
/docs/                 - Architecture & setup guides
/grafana/dashboards/   - Pre-built Grafana dashboards
/demo/                 - Demo scripts & presentation
/tests/                - Integration & unit tests
```

## 🚀 Deployment Modes

### Mode A: Local (Recommended for Assessment)
```bash
cd infra/local
docker-compose up -d
```

### Mode B: AWS Production
```bash
cd infra/aws
terraform init
terraform apply
```

## 📚 Documentation

- [Architecture Details](docs/architecture.md)
- [Local Setup Guide](docs/setup_local.md)
- [AWS Setup Guide](docs/setup_aws.md)
- [API Specification](docs/api_spec.yaml)
- [Grading Checklist](docs/grading_checklist.md)

## 🎬 Demo & Presentation

- [Demo Script](demo/demo_script.txt) - Step-by-step commands
- [Video Script](demo/short_demo_video_script.txt) - 5-10 min presentation
- [Slides](demo/slides.pptx) - 10 slides with speaker notes

## ✅ Features Implemented

- ✅ End-to-end service ordering workflow
- ✅ ONAP orchestration integration (mock + real)
- ✅ Real-time monitoring & alarming
- ✅ Kafka event streaming
- ✅ SLA assurance engine
- ✅ Grafana dashboards
- ✅ REST APIs with OpenAPI specs
- ✅ JWT authentication
- ✅ Unit & integration tests
- ✅ Docker & Kubernetes ready
- ✅ AWS deployment automation

## 🧪 Testing

```bash
# Run all tests
./tests/run_tests.sh

# Integration smoke test
./tests/integration_smoke_test.sh
```

## 📊 Grading Rubric Mapping

See [grading_checklist.md](docs/grading_checklist.md) for detailed feature → points mapping.

## 🎓 Assessment Submission Package

1. ✅ Complete source code (this repository)
2. ✅ Demo video (record using demo_script.txt)
3. ✅ Presentation slides (demo/slides.pptx)
4. ✅ Documentation (all in /docs)
5. ✅ Test results (./tests/run_tests.sh output)

## 💡 Known Limitations

- ONAP mock simulates basic orchestration (full ONAP requires 32GB+ RAM)
- Local mode uses single Kafka broker (not HA)
- ML SLA prediction is optional extra credit feature
- JWT tokens are demo-only (use proper PKI in production)

## 🆘 Troubleshooting

**Port conflicts**: Edit `infra/local/.env` to change ports  
**Memory issues**: Reduce replicas in docker-compose.yml  
**Kafka connection**: Wait 30s for Kafka to be ready

## 📞 Support

For questions during assessment, refer to:
- Architecture diagrams in `/docs`
- API examples in `/docs/api_spec.yaml`
- Demo logs in `/demo/sample_output.log`

---

**Author**: Student Name  
**Course**: Cloud-Native Systems  
**Project**: OSS/BSS Prototype (Project 20)  
**Date**: November 2025
