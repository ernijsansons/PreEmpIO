#!/bin/bash
# Initial setup script for Domain Radar

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${GREEN}Domain Radar Setup Script${NC}"
echo "========================="
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version | cut -d' ' -f2)
required_version="3.11"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then 
    echo -e "${YELLOW}Warning: Python $required_version or higher is required. You have $python_version${NC}"
fi

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Create necessary directories
echo "Creating directory structure..."
mkdir -p {data,output,logs,config,backups}
mkdir -p data/{monitoring,cache,exports}
mkdir -p output/{reports,exports,scans}
mkdir -p monitoring/grafana/{dashboards,datasources}

# Copy environment template
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cp .env.example .env
    echo -e "${YELLOW}Please edit .env file with your API keys and configuration${NC}"
fi

# Initialize Git hooks
echo "Setting up Git hooks..."
cat > .git/hooks/pre-commit << 'EOF'
#!/bin/bash
# Pre-commit hook for Domain Radar

# Run linting
echo "Running linting checks..."
ruff check src/
black --check src/

# Run type checking
echo "Running type checks..."
mypy src/

# Run tests
echo "Running tests..."
pytest tests/ -v --tb=short

echo "All checks passed!"
EOF

chmod +x .git/hooks/pre-commit

# Download GeoIP database (for domain geographic analysis)
echo "Downloading GeoIP database..."
mkdir -p data/geoip
cd data/geoip
wget -q https://github.com/P3TERX/GeoLite.mmdb/raw/download/GeoLite2-City.mmdb
wget -q https://github.com/P3TERX/GeoLite.mmdb/raw/download/GeoLite2-ASN.mmdb
cd ../..

# Create initial configuration
echo "Creating initial configuration..."
cat > config/settings.yml << 'EOF'
# Domain Radar Configuration
scanner:
  threads: 10
  batch_size: 100
  timeout: 30
  retries: 3

monitoring:
  check_interval: 3600  # 1 hour
  alert_cooldown: 7200  # 2 hours

export:
  formats: ["excel", "csv", "json"]
  compress: true

cache:
  ttl: 86400  # 24 hours
  max_size: 1000000  # entries
EOF

# Setup completion script
echo "Setting up command completion..."
cat > domain-radar-completion.bash << 'EOF'
# Bash completion for domain-radar
_domain_radar_complete() {
    local cur prev opts
    COMPREPLY=()
    cur="${COMP_WORDS[COMP_CWORD]}"
    prev="${COMP_WORDS[COMP_CWORD-1]}"
    opts="scan monitor analyze export help"
    
    case "${prev}" in
        scan)
            COMPREPLY=( $(compgen -W "--keywords --min-score --export-format --limit" -- ${cur}) )
            return 0
            ;;
        monitor)
            COMPREPLY=( $(compgen -W "add remove list status" -- ${cur}) )
            return 0
            ;;
        export)
            COMPREPLY=( $(compgen -W "--format --output --compress" -- ${cur}) )
            return 0
            ;;
        *)
            ;;
    esac
    
    COMPREPLY=( $(compgen -W "${opts}" -- ${cur}) )
}

complete -F _domain_radar_complete domain-radar
complete -F _domain_radar_complete python -m src.main
EOF

echo ""
echo -e "${GREEN}Setup completed successfully!${NC}"
echo ""
echo "Next steps:"
echo "1. Edit .env file with your API keys"
echo "2. Run 'source venv/bin/activate' to activate virtual environment"
echo "3. Run './scripts/deploy.sh up' to start services"
echo "4. Visit http://localhost:8080 for the dashboard"
echo ""
echo "For bash completion, run: source domain-radar-completion.bash"