#!/bin/bash
# Deployment script for Domain Radar

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

# Check if .env file exists
if [ ! -f .env ]; then
    print_error ".env file not found. Please create one from .env.example"
    exit 1
fi

# Load environment variables
export $(cat .env | grep -v '^#' | xargs)

# Check required environment variables
required_vars=("NAMECHEAP_API_KEY" "GODADDY_API_KEY" "DB_PASSWORD" "API_KEY")
for var in "${required_vars[@]}"; do
    if [ -z "${!var}" ]; then
        print_error "Required environment variable $var is not set"
        exit 1
    fi
done

# Parse command line arguments
COMMAND=${1:-"help"}
ENVIRONMENT=${2:-"production"}

case $COMMAND in
    "build")
        print_status "Building Docker images..."
        docker-compose build
        ;;
        
    "up")
        print_status "Starting services..."
        docker-compose up -d
        
        print_status "Waiting for services to be healthy..."
        sleep 10
        
        print_status "Running database migrations..."
        docker-compose exec scanner python -m src.database.migrate
        
        print_status "Services started successfully!"
        docker-compose ps
        ;;
        
    "down")
        print_status "Stopping services..."
        docker-compose down
        ;;
        
    "restart")
        print_status "Restarting services..."
        docker-compose restart
        ;;
        
    "logs")
        SERVICE=${2:-""}
        if [ -z "$SERVICE" ]; then
            docker-compose logs -f
        else
            docker-compose logs -f $SERVICE
        fi
        ;;
        
    "scale")
        WORKERS=${2:-3}
        print_status "Scaling scanner to $WORKERS workers..."
        docker-compose up -d --scale scanner=$WORKERS
        ;;
        
    "backup")
        print_status "Creating backup..."
        BACKUP_DIR="backups/$(date +'%Y%m%d_%H%M%S')"
        mkdir -p $BACKUP_DIR
        
        # Backup database
        docker-compose exec postgres pg_dump -U domainradar domainradar > $BACKUP_DIR/database.sql
        
        # Backup Redis
        docker-compose exec redis redis-cli SAVE
        docker cp $(docker-compose ps -q redis):/data/dump.rdb $BACKUP_DIR/redis.rdb
        
        # Backup configuration
        cp -r config/ $BACKUP_DIR/config/
        
        print_status "Backup created in $BACKUP_DIR"
        ;;
        
    "restore")
        BACKUP_DIR=$2
        if [ -z "$BACKUP_DIR" ]; then
            print_error "Please specify backup directory"
            exit 1
        fi
        
        print_warning "This will restore from backup $BACKUP_DIR. Continue? (y/n)"
        read -r response
        if [[ "$response" != "y" ]]; then
            exit 0
        fi
        
        print_status "Restoring from backup..."
        
        # Restore database
        docker-compose exec -T postgres psql -U domainradar domainradar < $BACKUP_DIR/database.sql
        
        # Restore Redis
        docker cp $BACKUP_DIR/redis.rdb $(docker-compose ps -q redis):/data/dump.rdb
        docker-compose restart redis
        
        print_status "Restore completed"
        ;;
        
    "update")
        print_status "Updating Domain Radar..."
        
        # Pull latest changes
        git pull origin main
        
        # Rebuild images
        docker-compose build
        
        # Run migrations
        docker-compose exec scanner python -m src.database.migrate
        
        # Restart services
        docker-compose up -d
        
        print_status "Update completed"
        ;;
        
    "status")
        print_status "Service Status:"
        docker-compose ps
        
        echo ""
        print_status "System Health:"
        curl -s http://localhost:8080/api/health | jq .
        
        echo ""
        print_status "Recent Metrics:"
        curl -s http://localhost:8080/api/metrics | jq .
        ;;
        
    "scan")
        KEYWORDS=${2:-""}
        print_status "Running domain scan..."
        
        if [ -z "$KEYWORDS" ]; then
            docker-compose run --rm scanner python -m src.main scan
        else
            docker-compose run --rm scanner python -m src.main scan --keywords "$KEYWORDS"
        fi
        ;;
        
    "monitor")
        DOMAIN=$2
        if [ -z "$DOMAIN" ]; then
            print_error "Please specify domain to monitor"
            exit 1
        fi
        
        print_status "Adding $DOMAIN to monitoring..."
        docker-compose exec scanner python -m src.scripts.add_monitor "$DOMAIN"
        ;;
        
    "help"|*)
        echo "Domain Radar Deployment Script"
        echo ""
        echo "Usage: ./deploy.sh [command] [options]"
        echo ""
        echo "Commands:"
        echo "  build              Build Docker images"
        echo "  up                 Start all services"
        echo "  down               Stop all services"
        echo "  restart            Restart all services"
        echo "  logs [service]     View logs (optionally for specific service)"
        echo "  scale [workers]    Scale scanner workers (default: 3)"
        echo "  backup             Create backup of data"
        echo "  restore [dir]      Restore from backup"
        echo "  update             Update to latest version"
        echo "  status             Show service status and health"
        echo "  scan [keywords]    Run domain scan"
        echo "  monitor [domain]   Add domain to monitoring"
        echo "  help               Show this help message"
        ;;
esac