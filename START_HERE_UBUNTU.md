# START HERE - Run Project on Fresh Ubuntu

Follow these steps in order. Copy and paste each command.

---

## STEP 1: Install Docker

Copy and paste these commands **ONE BY ONE**:

```bash
sudo apt update
```

```bash
sudo apt install -y ca-certificates curl gnupg lsb-release
```

```bash
sudo mkdir -p /etc/apt/keyrings
```

```bash
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
```

```bash
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
```

```bash
sudo apt update
```

```bash
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin
```

```bash
sudo systemctl start docker
```

```bash
sudo systemctl enable docker
```

```bash
sudo usermod -aG docker $USER
```

### ⚠️ IMPORTANT: LOG OUT AND LOG BACK IN NOW

After logging back in, verify Docker is working:

```bash
docker --version
```

You should see something like: `Docker version 24.x.x`

---

## STEP 2: Navigate to Project Folder

Change the path to match where your project is located:

```bash
cd ~/Downloads/Kiro
```

Or if it's somewhere else:

```bash
cd ~/Desktop/your-project-folder
```

Or:

```bash
cd /path/to/your/project
```

Verify you're in the right place:

```bash
ls -la
```

You should see folders: `infra`, `services`, `docs`, `frontend`

---

## STEP 3: Go to Docker Directory

```bash
cd infra/local
```

---

## STEP 4: Create Environment File

```bash
cp .env.example .env
```

---

## STEP 5: Start All Services

```bash
docker compose up -d
```

This will download images (first time takes 5-10 minutes) and start 15 containers.

---

## STEP 6: Wait for Services to Start

```bash
sleep 60
```

Wait 60 seconds for all services to initialize.

---

## STEP 7: Check Everything is Running

```bash
docker compose ps
```

You should see 13-15 containers with "Up" status.

---

## STEP 8: Test in Browser

Open these URLs in your browser:

- **Grafana**: http://localhost:3000
  - Username: `admin`
  - Password: `admin`

- **Prometheus**: http://localhost:9090

- **Frontend**: http://localhost:8080

---

## STEP 9: Test APIs (Optional)

```bash
curl http://localhost:8001/api/customers
```

```bash
curl http://localhost:8003/api/orders
```

---

## STEP 10: Run Complete Demo (Optional)

Go back to project root:

```bash
cd ../..
```

Run the demo:

```bash
chmod +x FINAL_EXECUTION_GUIDE.sh
./FINAL_EXECUTION_GUIDE.sh
```

This creates orders and saves output to `REAL_OUTPUT_FINAL/` folder.

---

## ✅ SUCCESS!

Your project is now running!

---

## Common Commands

### Stop all services:
```bash
cd infra/local
docker compose down
```

### Start services again:
```bash
cd infra/local
docker compose up -d
```

### View logs:
```bash
cd infra/local
docker compose logs
```

### View logs of specific service:
```bash
cd infra/local
docker compose logs order-service
```

### Restart from scratch (removes all data):
```bash
cd infra/local
docker compose down -v
docker compose up -d
```

---

## Troubleshooting

### "Permission denied" error:
```bash
sudo usermod -aG docker $USER
```
Then log out and log back in.

### "Port already in use" error:
```bash
sudo lsof -i :8080
sudo kill -9 <PID>
```

### Services not starting:
```bash
cd infra/local
docker compose logs
```

### Check Docker is running:
```bash
sudo systemctl status docker
```

---

## Quick Summary

```bash
# 1. Install Docker (see commands above)
# 2. Log out and log back in
# 3. Navigate to project
cd /path/to/project

# 4. Start services
cd infra/local
cp .env.example .env
docker compose up -d
sleep 60

# 5. Check status
docker compose ps

# 6. Open browser
# http://localhost:3000 (Grafana)
# http://localhost:9090 (Prometheus)
# http://localhost:8080 (Frontend)
```

---

## That's It! 🎉

Your OSS/BSS project is now running on Ubuntu!
