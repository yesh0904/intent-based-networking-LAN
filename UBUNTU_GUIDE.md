# Ubuntu Quick Start Guide

## Easy 3-Step Process

### Step 1: Check you're in the right directory
```bash
# First, check if you're in the project root
chmod +x ubuntu_check.sh
./ubuntu_check.sh
```

This will show you if all required directories exist.

### Step 2: Make scripts executable
```bash
chmod +x ubuntu_setup.sh ubuntu_run.sh ubuntu_stop.sh ubuntu_clean_restart.sh
```

### Step 3: Run setup (first time only)
```bash
./ubuntu_setup.sh
```

**Note:** If Docker was just installed, you'll need to log out and log back in, then run the script again.

### Step 3: Access the system
Open in your browser:
- Grafana: http://localhost:3000 (username: admin, password: admin)
- Prometheus: http://localhost:9090
- Frontend: http://localhost:8080

---

## Available Scripts

### `ubuntu_setup.sh`
- Installs Docker and Docker Compose (if needed)
- Starts all services
- Tests the APIs
- **Use this for first-time setup**

### `ubuntu_run.sh`
- Starts all services (Docker already installed)
- **Use this for subsequent runs**

### `ubuntu_stop.sh`
- Stops all services
- Keeps data intact

### `ubuntu_clean_restart.sh`
- Stops all services
- Removes all data
- Starts fresh
- **Use this if something goes wrong**

---

## Manual Commands (if scripts don't work)

### Install Docker
```bash
sudo apt update
sudo apt install -y docker.io docker-compose
sudo systemctl start docker
sudo systemctl enable docker
sudo usermod -aG docker $USER
```
Then log out and log back in.

### Start Services
```bash
cd infra/local
docker-compose up -d
sleep 60
```

### Check Status
```bash
cd infra/local
docker-compose ps
```

### Stop Services
```bash
cd infra/local
docker-compose down
```

---

## Troubleshooting

### Permission denied error
```bash
sudo usermod -aG docker $USER
```
Then log out and log back in.

### Port already in use
```bash
sudo lsof -i :8080
sudo kill -9 <PID>
```

### Services not starting
```bash
cd infra/local
docker-compose logs <service-name>
```

### Restart Docker
```bash
sudo systemctl restart docker
```

---

## Quick Reference

| Action | Command |
|--------|---------|
| First time setup | `./ubuntu_setup.sh` |
| Start services | `./ubuntu_run.sh` |
| Stop services | `./ubuntu_stop.sh` |
| Clean restart | `./ubuntu_clean_restart.sh` |
| View logs | `cd infra/local && docker-compose logs` |
| Check status | `cd infra/local && docker-compose ps` |

---

## What Gets Installed

- Docker Engine
- Docker Compose
- 15 containers:
  - PostgreSQL database
  - Kafka + Zookeeper
  - 8 microservices
  - Prometheus + Grafana
  - Frontend dashboard
  - Monitoring simulator

---

## System Requirements

- Ubuntu 20.04 or newer
- 8 GB RAM minimum (16 GB recommended)
- 10 GB free disk space
- Internet connection (for initial setup)

---

## Success Indicators

You'll know it's working when:
- ✓ All containers show "Up" status
- ✓ Grafana loads at http://localhost:3000
- ✓ APIs respond with JSON data
- ✓ No error messages in logs

---

## Need Help?

1. Check logs: `cd infra/local && docker-compose logs`
2. Restart: `./ubuntu_clean_restart.sh`
3. Check Docker: `sudo systemctl status docker`
4. Check resources: `docker system info`
