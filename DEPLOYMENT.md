# Deployment Guide - Digital Public Asset Framework

This guide covers various deployment options for the blockchain-based budget management system.

## 🚀 Deployment Options

### 1. Local Development Server

**Quick Start:**
```bash
# Clone repository
git clone <repository-url>
cd government-budget-blockchain

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Initialize database
python -c "from app import init_db; init_db()"

# (Optional) Load sample data
python init_sample_data.py

# Run application
python app.py
```

Access at: `http://localhost:5000`

---

### 2. Production Server (Gunicorn)

**Prerequisites:**
- Linux server (Ubuntu/Debian recommended)
- Python 3.8+
- Nginx (for reverse proxy)

**Step 1: Server Setup**
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install python3-pip python3-venv nginx -y

# Create application user
sudo useradd -m -s /bin/bash budgetapp
sudo su - budgetapp
```

**Step 2: Application Setup**
```bash
# Clone repository
git clone <repository-url>
cd government-budget-blockchain

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export SECRET_KEY='your-production-secret-key-here'
export FLASK_ENV='production'

# Initialize database
python -c "from app import init_db; init_db()"
```

**Step 3: Create Systemd Service**
```bash
# Exit to root user
exit

# Create service file
sudo nano /etc/systemd/system/budgetapp.service
```

Add this content:
```ini
[Unit]
Description=Digital Public Asset Framework
After=network.target

[Service]
User=budgetapp
Group=budgetapp
WorkingDirectory=/home/budgetapp/government-budget-blockchain
Environment="PATH=/home/budgetapp/government-budget-blockchain/venv/bin"
Environment="SECRET_KEY=your-production-secret-key"
Environment="FLASK_ENV=production"
ExecStart=/home/budgetapp/government-budget-blockchain/venv/bin/gunicorn -w 4 -b 127.0.0.1:8000 app:app

[Install]
WantedBy=multi-user.target
```

**Step 4: Configure Nginx**
```bash
sudo nano /etc/nginx/sites-available/budgetapp
```

Add this content:
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static {
        alias /home/budgetapp/government-budget-blockchain/static;
    }
}
```

**Step 5: Enable and Start Services**
```bash
# Enable Nginx site
sudo ln -s /etc/nginx/sites-available/budgetapp /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx

# Enable and start application
sudo systemctl enable budgetapp
sudo systemctl start budgetapp
sudo systemctl status budgetapp
```

---

### 3. Docker Deployment

**Prerequisites:**
- Docker
- Docker Compose

**Step 1: Build and Run**
```bash
# Clone repository
git clone <repository-url>
cd government-budget-blockchain

# Set environment variables
export SECRET_KEY='your-secret-key-here'

# Build and start
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

**Step 2: Access Application**
- Application: `http://localhost:5000`
- Database: Stored in `./data` volume

**Step 3: Management Commands**
```bash
# Initialize database
docker-compose exec web python -c "from app import init_db; init_db()"

# Load sample data
docker-compose exec web python init_sample_data.py

# Run tests
docker-compose exec web python test_blockchain.py

# View logs
docker-compose logs -f web

# Restart
docker-compose restart web
```

---

### 4. Cloud Deployment

#### AWS EC2

**Step 1: Launch Instance**
- Instance type: t2.medium or better
- OS: Ubuntu 20.04 LTS
- Security Group: Open ports 22 (SSH), 80 (HTTP), 443 (HTTPS)

**Step 2: Connect and Deploy**
```bash
# SSH into instance
ssh -i your-key.pem ubuntu@your-ec2-ip

# Follow Production Server steps above
```

#### AWS Elastic Beanstalk

**Step 1: Create `.ebextensions/python.config`**
```yaml
option_settings:
  aws:elasticbeanstalk:container:python:
    WSGIPath: app:app
```

**Step 2: Deploy**
```bash
# Install EB CLI
pip install awsebcli

# Initialize
eb init -p python-3.9 budget-blockchain

# Create environment
eb create budget-prod

# Deploy
eb deploy
```

#### Heroku

**Step 1: Create `Procfile`**
```
web: gunicorn app:app
```

**Step 2: Deploy**
```bash
# Login to Heroku
heroku login

# Create app
heroku create your-app-name

# Set environment variables
heroku config:set SECRET_KEY='your-secret-key'

# Deploy
git push heroku main

# Initialize database
heroku run python -c "from app import init_db; init_db()"
```

#### Google Cloud Platform (Cloud Run)

**Step 1: Build Container**
```bash
# Build image
gcloud builds submit --tag gcr.io/PROJECT_ID/budget-blockchain

# Deploy
gcloud run deploy budget-blockchain \
  --image gcr.io/PROJECT_ID/budget-blockchain \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

---

## 🔒 Security Checklist

### Before Production Deployment

- [ ] Change all default passwords
- [ ] Set strong SECRET_KEY
- [ ] Enable HTTPS/SSL
- [ ] Configure firewall
- [ ] Set up regular backups
- [ ] Enable logging
- [ ] Configure rate limiting
- [ ] Review user permissions
- [ ] Set up monitoring
- [ ] Configure error tracking

### Environment Variables

**Required:**
```bash
SECRET_KEY=<generate-strong-random-key>
FLASK_ENV=production
DATABASE_URL=<your-database-url>
```

**Generate Secret Key:**
```python
import secrets
print(secrets.token_hex(32))
```

---

## 📊 Performance Tuning

### Gunicorn Workers

```bash
# Calculate workers: (2 x CPU cores) + 1
gunicorn -w 9 -b 0.0.0.0:8000 app:app  # For 4 CPU cores
```

### Database Optimization

For production, consider PostgreSQL:
```bash
# Install PostgreSQL
sudo apt install postgresql postgresql-contrib

# Update DATABASE_URL
DATABASE_URL=postgresql://user:password@localhost/budget_blockchain
```

---

## 🔄 Backup Strategy

### Database Backup Script

```bash
#!/bin/bash
# backup.sh

BACKUP_DIR="/var/backups/budgetapp"
DATE=$(date +%Y%m%d_%H%M%S)
DB_FILE="budget_blockchain.db"

mkdir -p $BACKUP_DIR
cp /path/to/$DB_FILE $BACKUP_DIR/backup_$DATE.db

# Keep only last 30 days
find $BACKUP_DIR -name "backup_*.db" -mtime +30 -delete
```

**Cron Job:**
```bash
# Backup daily at 2 AM
0 2 * * * /path/to/backup.sh
```

---

## 📈 Monitoring

### Log Files

```bash
# Application logs
tail -f /var/log/budgetapp/app.log

# Nginx access logs
tail -f /var/log/nginx/access.log

# Nginx error logs
tail -f /var/log/nginx/error.log
```

### Health Checks

Add to your monitoring system:
```bash
# Check application
curl -f http://localhost:5000/ || exit 1

# Check blockchain integrity
curl -f http://localhost:5000/api/blockchain/verify || exit 1
```

---

## 🐛 Troubleshooting

### Application Won't Start

```bash
# Check logs
sudo journalctl -u budgetapp -n 50

# Test manually
cd /path/to/app
source venv/bin/activate
python app.py
```

### Database Issues

```bash
# Reset database (CAUTION: deletes all data)
rm budget_blockchain.db
python -c "from app import init_db; init_db()"
```

### Permission Issues

```bash
# Fix ownership
sudo chown -R budgetapp:budgetapp /path/to/app

# Fix permissions
chmod 755 /path/to/app
chmod 644 /path/to/app/*.py
```

---

## 🔧 Maintenance

### Update Application

```bash
# Stop service
sudo systemctl stop budgetapp

# Update code
cd /path/to/app
git pull

# Update dependencies
source venv/bin/activate
pip install -r requirements.txt

# Restart service
sudo systemctl start budgetapp
```

### Database Migration

```bash
# Backup first
cp budget_blockchain.db budget_blockchain.db.backup

# Run migrations (if applicable)
python migrate.py
```

---

## 📞 Support

For issues or questions:
- Check logs first
- Review documentation
- Contact system administrator
- Open GitHub issue

---

## ✅ Post-Deployment Verification

After deployment, verify:

1. **Application Access**: Can you access the web interface?
2. **Login**: Can you login with default credentials?
3. **Create Transaction**: Can you create a new transaction?
4. **Blockchain Verification**: Does blockchain verification pass?
5. **API Endpoints**: Are all API endpoints responding?
6. **Performance**: Is response time acceptable?
7. **Logs**: Are logs being written correctly?
8. **Backups**: Are backups configured and working?

---

**Deployment Complete! 🎉**