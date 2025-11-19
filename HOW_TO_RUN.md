# How to Run This Project - Complete Guide

## 📋 Prerequisites

Before starting, ensure you have:
- **Docker Desktop** installed and running
- **8-16 GB RAM** available
- **10 GB disk space**
- **macOS/Linux/Windows** with terminal access

---

## 🚀 Quick Start (3 Commands)

```bash
# 1. Navigate to project
cd ~/Desktop/Kiro/infra/local

# 2. Start all services
docker-compose up -d

# 3. Wait 60 seconds
sleep 60
```

**That's it! Your system is now running!**

---

## 📊 View the Output

### Option 1: Run Complete Demo Script
```bash
cd ~/Desktop/Kiro
./FINAL_EXECUTION_GUIDE.sh
```

This will:
- Show all running containers
- Test all APIs
- Create orders
- Display alarms
- Show metrics
- Save everything to files

### Option 2: Manual Testing

**Test APIs:**
```bash
# View orders
curl http://localhost:8003/api/orders | python3 -m json.tool

# View customers
curl http://localhost:8001/api/customers | python3 -m json.tool

# Create an order
curl -X POST http://localhost:8003/api/orders \
  -H "Content-Type: application/json" \
  -d '{"customer_id": 1, "service_id": 1}'
```

**View in Browser:**
- Grafana: http://localhost:3000 (admin/admin)
- Prometheus: http://localhost:9090

---

## 🛑 Stop the System

```bash
cd ~/Desktop/Kiro/infra/local
docker-compose down
```

---

## 🔄 Restart from Scratch

```bash
# Stop and remove everything
cd ~/Desktop/Kiro/infra/local
docker-compose down -v

# Start fresh
docker-compose up -d
sleep 60
```

---

## 📁 Project Structure

```
~/Desktop/Kiro/
├── infra/local/          # Docker Compose files
├── services/             # 8 microservices
├── frontend/             # React dashboard
├── docs/                 # Documentation
├── demo/                 # Demo scripts
└── FINAL_EXECUTION_GUIDE.sh  # Complete demo
```

---

## ✅ Verify It's Working

```bash
# Check containers
cd ~/Desktop/Kiro/infra/local
docker-compose ps

# All should show "Up" status
```

---

## 🎯 Complete Step-by-Step Guide

### Step 1: Start Docker Desktop
- Open Docker Desktop application
- Wait for it to start (green icon)

### Step 2: Navigate to Project
```bash
cd ~/Desktop/Kiro/infra/local
```

### Step 3: Start Services
```bash
docker-compose up -d
```

This starts 15 containers:
- PostgreSQL database
- Kafka + Zookeeper
- 8 microservices
- Prometheus + Grafana
- Frontend dashboard
- Monitoring simulator

### Step 4: Wait for Initialization
```bash
sleep 60
```

Services need time to start up.

### Step 5: Run Demo
```bash
cd ~/Desktop/Kiro
./FINAL_EXECUTION_GUIDE.sh
```

### Step 6: View Results
- Terminal: See all output
- Browser: http://localhost:3000 (Grafana)
- Browser: http://localhost:9090 (Prometheus)
- Files: ~/Desktop/Kiro/REAL_OUTPUT_FINAL/

---

## 🔍 Troubleshooting

### Problem: Docker not running
**Solution:**
```bash
# Open Docker Desktop and wait for it to start
# Then try again
```

### Problem: Port already in use
**Solution:**
```bash
# Kill process on port 8080
lsof -ti:8080 | xargs kill -9

# Restart services
cd ~/Desktop/Kiro/infra/local
docker-compose restart
```

### Problem: Services not starting
**Solution:**
```bash
# Check logs
cd ~/Desktop/Kiro/infra/local
docker-compose logs <service-name>

# Restart Docker Desktop
# Then run: docker-compose up -d
```

### Problem: Out of memory
**Solution:**
- Increase Docker memory to 8GB in Docker Desktop settings
- Restart Docker Desktop

---

## 📖 What Each Command Does

| Command | What It Does |
|---------|--------------|
| `cd ~/Desktop/Kiro/infra/local` | Navigate to infrastructure folder |
| `docker-compose up -d` | Start all 15 containers in background |
| `sleep 60` | Wait for services to initialize |
| `docker-compose ps` | Check container status |
| `docker-compose down` | Stop all containers |
| `docker-compose logs <service>` | View service logs |

---

## 🎓 For Assessment/Demo

**Complete Demo in One Command:**
```bash
cd ~/Desktop/Kiro && ./FINAL_EXECUTION_GUIDE.sh
```

This generates:
- All API responses
- Database dumps
- Service logs
- Prometheus metrics
- Kafka topics
- Complete summary

**Output saved to:** `~/Desktop/Kiro/REAL_OUTPUT_FINAL/`

---

## 📦 Create Submission Package

```bash
cd ~/Desktop/Kiro
./create_submission_package.sh
```

Creates: `~/Desktop/OSS_BSS_FINAL_SUBMISSION/`

---

## 🌐 Access URLs

| Service | URL | Credentials |
|---------|-----|-------------|
| Grafana | http://localhost:3000 | admin/admin |
| Prometheus | http://localhost:9090 | - |
| Order API | http://localhost:8003/api/orders | - |
| Customer API | http://localhost:8001/api/customers | - |
| Catalog API | http://localhost:8002/api/catalog | - |

---

## ⏱️ Time Required

- **First time setup:** 5 minutes
- **Subsequent runs:** 2 minutes
- **Complete demo:** 3 minutes
- **Total:** ~10 minutes

---

## 💡 Quick Tips

1. **Always wait 60 seconds** after starting services
2. **Check Docker Desktop** is running first
3. **Use the demo script** for complete output
4. **Take screenshots** of Grafana and Prometheus
5. **Save output files** for submission

---

## 🎯 Success Indicators

You'll know it's working when:
- ✅ All 13-15 containers show "Up" status
- ✅ APIs respond with JSON data
- ✅ Grafana loads at http://localhost:3000
- ✅ Orders can be created
- ✅ Metrics show in Prometheus

---

## 📞 Need Help?

Check these files:
- `README.md` - Project overview
- `QUICK_REFERENCE.md` - Command reference
- `docs/setup_local.md` - Detailed setup
- `docs/architecture.md` - System architecture

---

## ✅ Summary

**To run from beginning:**

```bash
# 1. Start Docker Desktop (GUI)

# 2. Run these commands:
cd ~/Desktop/Kiro/infra/local
docker-compose up -d
sleep 60

# 3. Run demo:
cd ~/Desktop/Kiro
./FINAL_EXECUTION_GUIDE.sh

# 4. View in browser:
# - http://localhost:3000 (Grafana)
# - http://localhost:9090 (Prometheus)
```

**That's it! Project is running with real output!** 🎉
