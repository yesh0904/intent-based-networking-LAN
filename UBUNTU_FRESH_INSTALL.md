# Running OSS/BSS Project on Fresh Ubuntu

## Complete Guide from Scratch

---

## Part 1: Install Docker (One-Time Setup)

### Step 1: Update Ubuntu
```bash
sudo apt update
```

### Step 2: Install Prerequisites
```bash
sudo apt install -y ca-certificates curl gnupg lsb-release
```

### Step 3: Add Docker's Official GPG Key
```bash
sudo mkdir -p /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
```

### Step 4: Add Docker Repository
```bash
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
```

### Step 5: Install Docker
```bash
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin
```

### Step 6: Start Docker Service
```bash
sudo systemctl start docker
sudo systemctl enable docker
```

### Step 7: Add Your User to Docker Group
```bash
sudo usermod -aG docker $USER
```

### Step 8: Log Out and Log Back In
**IMPORTANT:** You must log out of Ubuntu and log back in for the Docker permissions to work.

After logging back in, verify Docker works:
```bash
docker --version
docker compose version
```

---

## Part 2: Get the Project Files

### Option A: If you have the project folder already
```bash
cd /path/to/your/project
```

For example:
```bash
cd ~/Downloads/Kiro
```
or
```bash
cd ~/Desktop/project-folder
```

### Option B: If you need to clone from Git
```bash
git clone <repository-url>
cd <project-folder>
```

---

## Part 3: Run the Project

### Step 1: Navigate to the project directory
```bash
cd /path/to/your/project
```

Make sure you're in the right place by checking:
```bash
ls -la
```

You should see folders: `infra/`, `services/`, `docs/`, `frontend/`

### Step 2: Go to the Docker Compose directory
```bash
cd infra/local
```

### Step 3: Create environment file
```bash
cp .env.example .env
```

### Step 4: Start all services
```bash
docker-compose up -d
```

This will download and start 15 containers. First time will take 5-10 minutes to download images.

### Step 5: Wait for services to start
```bash
sleep 60
```

### Step 6: Check if everything is running
```bash
docker-compose ps
```

All services should show "Up" status.

---

## Part 4: Test the System

### Test APIs
```bash
# Test Customer Service
curl http://localhost:8001/api/customers

# Test Catalog Service
curl http://localhost:8002/api/catalog

# Test Order Service
curl http://localhost:8003/api/orders
```

### Open in Browser
- **Grafana**: http://localhost:3000 (username: `admin`, password: `admin`)
- **Prometheus**: http://localhost:9090
- **Frontend Dashboard**: http://localhost:8080

---

## Part 5: Run Complete Demo

### Go back to project root
```bash
cd ../..
```

### Run the demo script
```bash
./FINAL_EXECUTION_GUIDE.sh
```

This will create orders, show metrics, and save all output to `REAL_OUTPUT_FINAL/` folder.

---

## Common Commands

### Stop all services
```bash
cd infra/local
docker-compose down
```

### Start services again
```bash
cd infra/local
docker-compose up -d
```

### View logs of a specific service
```bash
cd infra/local
docker-compose logs order-service
```

### View logs of all services
```bash
cd infra/local
docker-compose logs
```

### Restart from scratch (removes all data)
```bash
cd infra/local
docker-compose down -v
docker-compose up -d
```

---

## Complete Command Summary

Here's everything in order:

```bash
# 1. Install Docker (one-time)
sudo apt update
sudo apt install -y ca-certificates curl gnupg lsb-release
sudo mkdir -p /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin
sudo systemctl start docker
sudo systemctl enable docker
sudo usermod -aG docker $USER
# Log out and log back in here!

# 2. Navigate to project
cd /path/to/your/project

# 3. Start services
cd infra/local
cp .env.example .env
docker-compose up -d
sleep 60

# 4. Check status
docker-compose ps

# 5. Test in browser
# Open: http://localhost:3000
# Open: http://localhost:9090
# Open: http://localhost:8080
```

---

## Troubleshooting

### Problem: "Permission denied" when running docker
**Solution:**
```bash
sudo usermod -aG docker $USER
```
Then log out and log back in.

### Problem: "Port already in use"
**Solution:**
```bash
sudo lsof -i :8080
sudo kill -9 <PID>
```

### Problem: Services not starting
**Solution:**
```bash
cd infra/local
docker-compose logs <service-name>
```

### Problem: Out of memory
**Solution:** Make sure your system has at least 8GB RAM available.

### Problem: Can't find directory
**Solution:** Make sure you're in the project root:
```bash
pwd
ls -la
```
You should see `infra/`, `services/`, etc.

---

## What You Should See

### After `docker-compose ps`:
```
NAME                    STATUS
oss-postgres           Up
oss-kafka              Up
oss-zookeeper          Up
oss-prometheus         Up
oss-grafana            Up
oss-customer-service   Up
oss-catalog-service    Up
oss-order-service      Up
oss-billing-service    Up
oss-onap-integration   Up
oss-alarm-manager      Up
oss-assurance-service  Up
oss-frontend           Up
oss-monitoring-simulator Up
```

### In Grafana (http://localhost:3000):
- Login with admin/admin
- You'll see dashboards with metrics and graphs

### In Prometheus (http://localhost:9090):
- You'll see metrics from all services

---

## Quick Reference Card

| Task | Command |
|------|---------|
| Start services | `cd infra/local && docker-compose up -d` |
| Stop services | `cd infra/local && docker-compose down` |
| Check status | `cd infra/local && docker-compose ps` |
| View logs | `cd infra/local && docker-compose logs` |
| Restart fresh | `cd infra/local && docker-compose down -v && docker-compose up -d` |
| Test APIs | `curl http://localhost:8003/api/orders` |

---

## Time Required

- **Docker installation**: 5-10 minutes
- **First-time service start**: 5-10 minutes (downloading images)
- **Subsequent starts**: 1-2 minutes
- **Total first-time setup**: ~15-20 minutes

---

## Success Checklist

- ✅ Docker installed and running
- ✅ User added to docker group
- ✅ Logged out and back in
- ✅ In correct project directory
- ✅ All 15 containers showing "Up" status
- ✅ Grafana accessible at http://localhost:3000
- ✅ APIs responding with data

---

## Need Help?

1. Check you're in the right directory: `pwd`
2. Check Docker is running: `sudo systemctl status docker`
3. Check container logs: `cd infra/local && docker-compose logs`
4. Restart Docker: `sudo systemctl restart docker`
5. Restart containers: `cd infra/local && docker-compose restart`

---

**That's it! Your OSS/BSS system should now be running!** 🎉
