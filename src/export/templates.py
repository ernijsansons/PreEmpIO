"""Template engine for report generation"""

from typing import Dict, List, Optional
from pathlib import Path


class TemplateEngine:
    """Manages report templates"""
    
    @staticmethod
    def get_executive_summary_template() -> str:
        """Executive summary HTML template"""
        return '''
<!DOCTYPE html>
<html>
<head>
    <title>Domain Investment Executive Summary</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background: #f5f5f5;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
        }
        .header h1 {
            margin: 0;
            font-size: 2.5em;
        }
        .header .date {
            opacity: 0.9;
            font-size: 1.1em;
        }
        .metrics {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        .metric-card {
            background: white;
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            text-align: center;
        }
        .metric-card h3 {
            margin: 0 0 10px 0;
            color: #666;
            font-size: 0.9em;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        .metric-card .value {
            font-size: 2.5em;
            font-weight: bold;
            color: #667eea;
        }
        .section {
            background: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 20px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        .section h2 {
            color: #333;
            border-bottom: 2px solid #667eea;
            padding-bottom: 10px;
            margin-bottom: 20px;
        }
        .domain-list {
            list-style: none;
            padding: 0;
        }
        .domain-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 15px;
            border-bottom: 1px solid #eee;
            transition: background 0.2s;
        }
        .domain-item:hover {
            background: #f8f9fa;
        }
        .domain-name {
            font-weight: bold;
            font-size: 1.1em;
            color: #333;
        }
        .domain-metrics {
            display: flex;
            gap: 20px;
        }
        .domain-metric {
            text-align: center;
        }
        .domain-metric .label {
            font-size: 0.8em;
            color: #666;
            text-transform: uppercase;
        }
        .domain-metric .value {
            font-weight: bold;
            color: #667eea;
        }
        .alert {
            background: #fff3cd;
            border: 1px solid #ffeaa7;
            color: #856404;
            padding: 15px 20px;
            border-radius: 5px;
            margin-bottom: 20px;
        }
        .alert.urgent {
            background: #f8d7da;
            border-color: #f5c6cb;
            color: #721c24;
        }
        .action-required {
            background: #d4edda;
            border: 1px solid #c3e6cb;
            color: #155724;
            padding: 20px;
            border-radius: 5px;
            margin-top: 30px;
        }
        .trend-chart {
            height: 200px;
            position: relative;
            background: #f8f9fa;
            border-radius: 5px;
            padding: 20px;
            margin: 20px 0;
        }
        @media print {
            body {
                background: white;
            }
            .section {
                box-shadow: none;
                border: 1px solid #ddd;
            }
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>Domain Investment Executive Summary</h1>
        <div class="date">Generated: {{ generated_at.strftime('%B %d, %Y at %I:%M %p') }}</div>
    </div>
    
    {% if immediate_action_count > 0 %}
    <div class="alert urgent">
        <strong>⚡ Immediate Action Required:</strong> {{ immediate_action_count }} premium domains require immediate registration!
    </div>
    {% endif %}
    
    <div class="metrics">
        <div class="metric-card">
            <h3>Portfolio Value</h3>
            <div class="value">${{ portfolio.total_value|currency }}</div>
        </div>
        <div class="metric-card">
            <h3>Total Opportunities</h3>
            <div class="value">{{ total_opportunities }}</div>
        </div>
        <div class="metric-card">
            <h3>Current ROI</h3>
            <div class="value">{{ portfolio.current_roi|percentage }}</div>
        </div>
        <div class="metric-card">
            <h3>Projected Return</h3>
            <div class="value">{{ portfolio.projected_annual_return|percentage }}</div>
        </div>
    </div>
    
    <div class="section">
        <h2>🏆 Top Investment Opportunities</h2>
        <ul class="domain-list">
            {% for domain in top_domains %}
            <li class="domain-item">
                <div class="domain-info">
                    <div class="domain-name">{{ domain.domain }}</div>
                    <div class="grade">Grade: {{ domain.investment_grade }}</div>
                </div>
                <div class="domain-metrics">
                    <div class="domain-metric">
                        <div class="label">Value</div>
                        <div class="value">${{ domain.predicted_value|currency }}</div>
                    </div>
                    <div class="domain-metric">
                        <div class="label">ROI</div>
                        <div class="value">{{ domain.roi_projection|percentage }}</div>
                    </div>
                    <div class="domain-metric">
                        <div class="label">Score</div>
                        <div class="value">{{ domain.overall_score|round(1) }}</div>
                    </div>
                </div>
            </li>
            {% endfor %}
        </ul>
    </div>
    
    <div class="section">
        <h2>📈 Trending Markets</h2>
        <div class="trend-chart">
            <!-- Trend visualization would go here -->
        </div>
        <ul>
            {% for trend in top_trends %}
            <li>
                <strong>{{ trend.term }}</strong> - 
                Current: {{ (trend.current_momentum * 100)|round(1) }}% → 
                Predicted: {{ (trend.predicted_momentum * 100)|round(1) }}%
                (Growth: {{ (trend.growth_potential * 100)|round(1) }}%)
            </li>
            {% endfor %}
        </ul>
    </div>
    
    <div class="section">
        <h2>💼 Portfolio Analysis</h2>
        <div class="metrics">
            <div class="metric-card">
                <h3>Average Score</h3>
                <div class="value">{{ portfolio.average_score|round(1) }}</div>
            </div>
            <div class="metric-card">
                <h3>Risk Level</h3>
                <div class="value">{{ portfolio.risk_score|round(1) }}%</div>
            </div>
            <div class="metric-card">
                <h3>Diversification</h3>
                <div class="value">{{ (portfolio.diversification_score * 100)|round(1) }}%</div>
            </div>
        </div>
    </div>
    
    <div class="action-required">
        <h3>🎯 Recommended Actions</h3>
        <ol>
            <li>Register top {{ immediate_action_count }} domains immediately (investment: ${{ investment_required|currency }})</li>
            <li>Set up monitoring for {{ high_value_count }} high-value opportunities</li>
            <li>Review portfolio rebalancing suggestions</li>
            <li>Schedule follow-up analysis in 7 days</li>
        </ol>
    </div>
</body>
</html>
        '''
    
    @staticmethod
    def get_domain_analysis_template() -> str:
        """Domain analysis HTML template"""
        return '''
<!DOCTYPE html>
<html>
<head>
    <title>Domain Analysis: {{ domain.domain }}</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 1000px;
            margin: 0 auto;
            padding: 20px;
        }
        .domain-header {
            text-align: center;
            padding: 40px 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border-radius: 10px;
            margin-bottom: 30px;
        }
        .domain-header h1 {
            margin: 0;
            font-size: 3em;
            letter-spacing: 2px;
        }
        .investment-grade {
            display: inline-block;
            background: rgba(255,255,255,0.2);
            padding: 10px 30px;
            border-radius: 50px;
            font-size: 1.5em;
            margin-top: 20px;
        }
        .score-grid {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 20px;
            margin-bottom: 30px;
        }
        .score-card {
            background: white;
            border: 2px solid #eee;
            padding: 20px;
            text-align: center;
            border-radius: 10px;
            transition: all 0.3s;
        }
        .score-card:hover {
            border-color: #667eea;
            transform: translateY(-5px);
            box-shadow: 0 5px 20px rgba(0,0,0,0.1);
        }
        .score-card h3 {
            margin: 0 0 10px 0;
            color: #666;
            font-size: 0.9em;
        }
        .score-value {
            font-size: 2.5em;
            font-weight: bold;
            color: #667eea;
        }
        .section {
            background: white;
            border: 1px solid #eee;
            padding: 30px;
            margin-bottom: 20px;
            border-radius: 10px;
        }
        .risk-analysis {
            background: #fff5f5;
            border-color: #fee;
        }
        .opportunity-analysis {
            background: #f5fff5;
            border-color: #efe;
        }
        .availability-grid {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 20px;
        }
        .availability-section h4 {
            margin-top: 0;
            color: #667eea;
        }
        .available {
            color: #28a745;
            font-weight: bold;
        }
        .unavailable {
            color: #dc3545;
        }
        .action-timeline {
            position: relative;
            padding-left: 40px;
        }
        .action-timeline::before {
            content: '';
            position: absolute;
            left: 10px;
            top: 0;
            bottom: 0;
            width: 2px;
            background: #667eea;
        }
        .timeline-item {
            position: relative;
            margin-bottom: 30px;
        }
        .timeline-item::before {
            content: '';
            position: absolute;
            left: -35px;
            top: 5px;
            width: 12px;
            height: 12px;
            background: #667eea;
            border-radius: 50%;
        }
        .timeline-item h4 {
            margin: 0 0 10px 0;
            color: #667eea;
        }
        .timeline-item ul {
            margin: 0;
            padding-left: 20px;
        }
    </style>
</head>
<body>
    <div class="domain-header">
        <h1>{{ domain.domain }}</h1>
        <div class="investment-grade">Grade: {{ domain.investment_grade }}</div>
    </div>
    
    <div class="score-grid">
        <div class="score-card">
            <h3>Overall Score</h3>
            <div class="score-value">{{ domain.overall_score|round(1) }}</div>
        </div>
        <div class="score-card">
            <h3>Market Score</h3>
            <div class="score-value">{{ domain.market_score|round(1) }}</div>
        </div>
        <div class="score-card">
            <h3>Brand Score</h3>
            <div class="score-value">{{ domain.brand_score|round(1) }}</div>
        </div>
        <div class="score-card">
            <h3>Technical Score</h3>
            <div class="score-value">{{ domain.technical_score|round(1) }}</div>
        </div>
    </div>
    
    <div class="section">
        <h2>💰 Investment Metrics</h2>
        <div class="metrics-grid">
            <p><strong>Predicted Value:</strong> ${{ investment_metrics.predicted_value|currency }}</p>
            <p><strong>ROI Projection:</strong> {{ domain.roi_projection|percentage }}</p>
            <p><strong>Payback Period:</strong> {{ investment_metrics.payback_period }} months</p>
            <p><strong>Break-even Price:</strong> ${{ investment_metrics.break_even_price|currency }}</p>
            <p><strong>Target Exit Price:</strong> ${{ investment_metrics.target_exit_price|currency }}</p>
            <p><strong>Recommended Holding:</strong> {{ investment_metrics.holding_period_recommendation }}</p>
        </div>
    </div>
    
    {% if availability %}
    <div class="section">
        <h2>🌐 Availability Status</h2>
        <div class="availability-grid">
            <div class="availability-section">
                <h4>Domain Availability</h4>
                <ul>
                    {% for tld, result in availability.domains.items() %}
                    <li>
                        {{ domain.domain.split('.')[0] }}{{ tld }}: 
                        <span class="{% if result.available %}available{% else %}unavailable{% endif %}">
                            {% if result.available %}Available{% else %}Taken{% endif %}
                        </span>
                    </li>
                    {% endfor %}
                </ul>
            </div>
            <div class="availability-section">
                <h4>Social Media Availability</h4>
                <ul>
                    {% for platform, result in availability.social.items() %}
                    <li>
                        {{ platform|title }}: 
                        <span class="{% if result.available %}available{% else %}unavailable{% endif %}">
                            {% if result.available %}Available{% else %}Taken{% endif %}
                        </span>
                    </li>
                    {% endfor %}
                </ul>
            </div>
        </div>
    </div>
    {% endif %}
    
    <div class="section risk-analysis">
        <h2>⚠️ Risk Analysis</h2>
        <p><strong>Overall Risk Level:</strong> {{ risk_analysis.overall_risk_level }}</p>
        {% if risk_analysis.risks %}
        <ul>
            {% for risk in risk_analysis.risks %}
            <li>
                <strong>{{ risk.type }} ({{ risk.severity }}):</strong> {{ risk.mitigation }}
            </li>
            {% endfor %}
        </ul>
        {% else %}
        <p>No significant risks identified.</p>
        {% endif %}
    </div>
    
    <div class="section">
        <h2>📋 Action Plan</h2>
        <div class="action-timeline">
            {% for phase in action_plan %}
            <div class="timeline-item">
                <h4>{{ phase.timeframe }}</h4>
                <ul>
                    {% for action in phase.actions %}
                    <li>{{ action }}</li>
                    {% endfor %}
                </ul>
            </div>
            {% endfor %}
        </div>
    </div>
    
    {% if domain.similar_domains %}
    <div class="section">
        <h2>💡 Similar Domain Sales</h2>
        <ul>
            {% for similar in domain.similar_domains[:5] %}
            <li>
                <strong>{{ similar.domain }}</strong> - 
                Sold for ${{ similar.sale_price|currency }} 
                ({{ similar.days_ago }} days ago, 
                {{ (similar.similarity * 100)|round(0) }}% similarity)
            </li>
            {% endfor %}
        </ul>
    </div>
    {% endif %}
</body>
</html>
        '''
    
    @staticmethod
    def get_portfolio_template() -> str:
        """Portfolio report HTML template"""
        return '''
<!DOCTYPE html>
<html>
<head>
    <title>Domain Portfolio Report</title>
    <style>
        /* Styles would be similar to above templates */
    </style>
</head>
<body>
    <h1>Portfolio Analysis Report</h1>
    <!-- Portfolio content here -->
</body>
</html>
        '''
    
    @staticmethod
    def create_template_files(output_dir: Path):
        """Create template files in the specified directory"""
        templates_dir = output_dir / "templates"
        templates_dir.mkdir(parents=True, exist_ok=True)
        
        # Executive Summary
        with open(templates_dir / "executive_summary.html", "w") as f:
            f.write(TemplateEngine.get_executive_summary_template())
        
        # Domain Analysis
        with open(templates_dir / "domain_analysis.html", "w") as f:
            f.write(TemplateEngine.get_domain_analysis_template())
        
        # Portfolio Report
        with open(templates_dir / "portfolio_report.html", "w") as f:
            f.write(TemplateEngine.get_portfolio_template())
        
        # Market Report (placeholder)
        with open(templates_dir / "market_report.html", "w") as f:
            f.write('''
<!DOCTYPE html>
<html>
<head>
    <title>Market Analysis Report</title>
</head>
<body>
    <h1>Market Analysis</h1>
    <p>Market report template placeholder</p>
</body>
</html>
            ''')