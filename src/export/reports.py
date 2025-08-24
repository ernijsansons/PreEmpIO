"""Advanced report generation"""

from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from jinja2 import Environment, FileSystemLoader, select_autoescape
from loguru import logger

from ..scoring.models import DomainScore, PortfolioAnalysis
from ..trends.base import TrendPrediction
from ..availability.engine import AvailabilityReport


class ReportGenerator:
    """Generate professional reports from domain data"""
    
    def __init__(self, template_dir: Optional[Path] = None):
        self.template_dir = template_dir or Path(__file__).parent / "templates"
        self.env = Environment(
            loader=FileSystemLoader(str(self.template_dir)),
            autoescape=select_autoescape(['html', 'xml'])
        )
        
        # Add custom filters
        self.env.filters['currency'] = self._currency_filter
        self.env.filters['percentage'] = self._percentage_filter
        self.env.filters['truncate_text'] = self._truncate_filter
    
    def generate_executive_summary(self,
                                 domain_scores: List[DomainScore],
                                 portfolio: PortfolioAnalysis,
                                 trends: List[TrendPrediction]) -> str:
        """Generate executive summary report"""
        # Prepare data
        top_domains = sorted(domain_scores, key=lambda x: x.overall_score, reverse=True)[:10]
        top_trends = sorted(trends, key=lambda x: x.investment_score, reverse=True)[:5]
        
        # Calculate key metrics
        high_value_count = sum(1 for d in domain_scores if d.predicted_value > 10000)
        immediate_action_count = sum(1 for d in domain_scores if d.overall_score >= 85)
        
        context = {
            'generated_at': datetime.now(),
            'portfolio': portfolio,
            'top_domains': top_domains,
            'top_trends': top_trends,
            'total_opportunities': len(domain_scores),
            'high_value_count': high_value_count,
            'immediate_action_count': immediate_action_count,
            'investment_required': sum(d.predicted_value * 0.1 for d in top_domains),  # 10% of value
        }
        
        template = self.env.get_template('executive_summary.html')
        return template.render(**context)
    
    def generate_domain_analysis(self,
                               domain_score: DomainScore,
                               availability: Optional[AvailabilityReport] = None,
                               trend: Optional[TrendPrediction] = None) -> str:
        """Generate detailed analysis for a single domain"""
        context = {
            'domain': domain_score,
            'availability': availability,
            'trend': trend,
            'generated_at': datetime.now(),
            'investment_metrics': self._calculate_investment_metrics(domain_score),
            'risk_analysis': self._analyze_risks(domain_score),
            'action_plan': self._create_action_plan(domain_score, availability)
        }
        
        template = self.env.get_template('domain_analysis.html')
        return template.render(**context)
    
    def generate_portfolio_report(self,
                                portfolio: PortfolioAnalysis,
                                domain_scores: List[DomainScore]) -> str:
        """Generate comprehensive portfolio report"""
        # Group domains by grade
        domains_by_grade = {}
        for score in domain_scores:
            grade = score.investment_grade
            if grade not in domains_by_grade:
                domains_by_grade[grade] = []
            domains_by_grade[grade].append(score)
        
        # Calculate additional metrics
        metrics = {
            'value_at_risk': self._calculate_var(domain_scores),
            'expected_return': portfolio.projected_annual_return,
            'diversification_rating': self._rate_diversification(portfolio),
            'liquidity_rating': self._rate_liquidity(portfolio),
            'quality_distribution': self._analyze_quality_distribution(domains_by_grade)
        }
        
        context = {
            'portfolio': portfolio,
            'domains_by_grade': domains_by_grade,
            'metrics': metrics,
            'generated_at': datetime.now(),
            'improvement_opportunities': self._identify_improvements(portfolio, domain_scores)
        }
        
        template = self.env.get_template('portfolio_report.html')
        return template.render(**context)
    
    def generate_market_report(self,
                             trends: List[TrendPrediction],
                             domain_scores: List[DomainScore]) -> str:
        """Generate market analysis report"""
        # Analyze market trends
        trending_industries = self._analyze_trending_industries(trends)
        market_opportunities = self._identify_market_opportunities(trends, domain_scores)
        
        context = {
            'trends': trends,
            'trending_industries': trending_industries,
            'market_opportunities': market_opportunities,
            'generated_at': datetime.now(),
            'market_forecast': self._generate_market_forecast(trends),
            'competitor_analysis': self._analyze_competition(domain_scores)
        }
        
        template = self.env.get_template('market_report.html')
        return template.render(**context)
    
    def _currency_filter(self, value: float) -> str:
        """Format currency values"""
        return f"${value:,.2f}"
    
    def _percentage_filter(self, value: float) -> str:
        """Format percentage values"""
        return f"{value:.1f}%"
    
    def _truncate_filter(self, text: str, length: int = 100) -> str:
        """Truncate text with ellipsis"""
        if len(text) <= length:
            return text
        return text[:length-3] + "..."
    
    def _calculate_investment_metrics(self, domain: DomainScore) -> Dict:
        """Calculate detailed investment metrics"""
        return {
            'payback_period': domain.time_to_profit,
            'irr': self._calculate_irr(domain),
            'break_even_price': domain.predicted_value * 0.7,
            'target_exit_price': domain.predicted_value * 2.5,
            'holding_period_recommendation': f"{domain.time_to_profit + 6}-{domain.time_to_profit + 12} months"
        }
    
    def _analyze_risks(self, domain: DomainScore) -> Dict:
        """Analyze domain risks in detail"""
        risks = []
        
        if domain.trademark_risk > 0.5:
            risks.append({
                'type': 'Trademark',
                'severity': 'High',
                'mitigation': 'Conduct thorough trademark search before registration'
            })
        
        if domain.market_saturation > 0.7:
            risks.append({
                'type': 'Market Saturation',
                'severity': 'Medium',
                'mitigation': 'Focus on unique value proposition and branding'
            })
        
        if len(domain.technical_issues) > 0:
            risks.append({
                'type': 'Technical',
                'severity': 'Low',
                'mitigation': 'Address technical issues: ' + ', '.join(domain.technical_issues)
            })
        
        return {
            'risks': risks,
            'overall_risk_level': 'High' if domain.risk_score > 70 else 'Medium' if domain.risk_score > 40 else 'Low'
        }
    
    def _create_action_plan(self, 
                          domain: DomainScore,
                          availability: Optional[AvailabilityReport]) -> List[Dict]:
        """Create step-by-step action plan"""
        actions = []
        
        # Immediate actions (0-24 hours)
        if domain.overall_score >= 80:
            actions.append({
                'timeframe': 'Immediate (0-24 hours)',
                'actions': [
                    f"Register {domain.domain} through preferred registrar",
                    "Enable privacy protection",
                    "Set up basic landing page with contact form"
                ]
            })
            
            if availability and availability.has_key_social:
                actions.append({
                    'timeframe': 'Day 1',
                    'actions': [
                        "Secure matching social media handles",
                        "Create consistent brand profiles",
                        "Set up email forwarding"
                    ]
                })
        
        # Week 1 actions
        actions.append({
            'timeframe': 'Week 1',
            'actions': [
                "List on premium marketplaces (Sedo, Afternic)",
                "Set minimum price at 3x predicted value",
                "Create professional logo concept",
                "Research comparable sales"
            ]
        })
        
        # Month 1 actions
        actions.append({
            'timeframe': 'Month 1',
            'actions': [
                "Develop basic brand guidelines",
                "Create pitch deck for potential buyers",
                "Network with domain brokers",
                "Monitor similar domain sales"
            ]
        })
        
        return actions
    
    def _calculate_var(self, domain_scores: List[DomainScore]) -> float:
        """Calculate Value at Risk"""
        values = [d.predicted_value for d in domain_scores]
        if not values:
            return 0
        
        # Simple VaR calculation (5th percentile)
        import numpy as np
        return np.percentile(values, 5)
    
    def _rate_diversification(self, portfolio: PortfolioAnalysis) -> str:
        """Rate portfolio diversification"""
        if portfolio.diversification_score >= 0.8:
            return "Excellent"
        elif portfolio.diversification_score >= 0.6:
            return "Good"
        elif portfolio.diversification_score >= 0.4:
            return "Fair"
        else:
            return "Poor"
    
    def _rate_liquidity(self, portfolio: PortfolioAnalysis) -> str:
        """Rate portfolio liquidity"""
        if portfolio.liquidity_score >= 0.7:
            return "High"
        elif portfolio.liquidity_score >= 0.5:
            return "Medium"
        else:
            return "Low"
    
    def _analyze_quality_distribution(self, domains_by_grade: Dict) -> Dict:
        """Analyze quality distribution"""
        total = sum(len(domains) for domains in domains_by_grade.values())
        
        distribution = {}
        for grade, domains in domains_by_grade.items():
            distribution[grade] = {
                'count': len(domains),
                'percentage': (len(domains) / total * 100) if total > 0 else 0
            }
        
        return distribution
    
    def _identify_improvements(self, 
                             portfolio: PortfolioAnalysis,
                             domain_scores: List[DomainScore]) -> List[str]:
        """Identify portfolio improvement opportunities"""
        improvements = []
        
        if portfolio.average_score < 60:
            improvements.append("Focus on acquiring higher quality domains (A-grade or better)")
        
        if portfolio.diversification_score < 0.5:
            improvements.append("Improve TLD diversification beyond .com domains")
        
        if portfolio.risk_score > 60:
            improvements.append("Reduce portfolio risk by selling high-risk domains")
        
        # Check for concentration
        if portfolio.tld_distribution:
            max_concentration = max(portfolio.tld_distribution.values())
            if max_concentration > portfolio.total_domains * 0.5:
                improvements.append("Reduce TLD concentration risk")
        
        return improvements
    
    def _analyze_trending_industries(self, trends: List[TrendPrediction]) -> List[Dict]:
        """Analyze trending industries"""
        industry_scores = {}
        
        for trend in trends:
            industries = trend.metadata.get('industries', ['general'])
            for industry in industries:
                if industry not in industry_scores:
                    industry_scores[industry] = []
                industry_scores[industry].append(trend.investment_score)
        
        # Calculate average scores
        trending = []
        for industry, scores in industry_scores.items():
            avg_score = sum(scores) / len(scores)
            trending.append({
                'industry': industry,
                'score': avg_score,
                'trend_count': len(scores)
            })
        
        return sorted(trending, key=lambda x: x['score'], reverse=True)
    
    def _identify_market_opportunities(self,
                                     trends: List[TrendPrediction],
                                     domain_scores: List[DomainScore]) -> List[Dict]:
        """Identify market opportunities"""
        opportunities = []
        
        # High-growth, low-competition opportunities
        for trend in trends:
            if trend.growth_potential > 0.5 and trend.current_momentum < 0.4:
                # Count available domains for this trend
                available_count = sum(
                    1 for d in domain_scores
                    if trend.term in d.domain.lower() and d.overall_score > 70
                )
                
                opportunities.append({
                    'trend': trend.term,
                    'growth_potential': trend.growth_potential,
                    'current_competition': trend.current_momentum,
                    'available_domains': available_count,
                    'opportunity_score': trend.investment_score
                })
        
        return sorted(opportunities, key=lambda x: x['opportunity_score'], reverse=True)
    
    def _generate_market_forecast(self, trends: List[TrendPrediction]) -> Dict:
        """Generate market forecast"""
        # Average momentum
        current_avg = sum(t.current_momentum for t in trends) / len(trends) if trends else 0
        predicted_avg = sum(t.predicted_momentum for t in trends) / len(trends) if trends else 0
        
        return {
            'current_market_momentum': current_avg,
            'predicted_market_momentum': predicted_avg,
            'growth_rate': (predicted_avg - current_avg) / max(current_avg, 0.1),
            'hot_sectors': [t.term for t in trends if t.predicted_momentum > 0.7][:5],
            'emerging_sectors': [t.term for t in trends if t.growth_potential > 0.5][:5]
        }
    
    def _analyze_competition(self, domain_scores: List[DomainScore]) -> Dict:
        """Analyze competition levels"""
        high_competition = sum(1 for d in domain_scores if d.market_saturation > 0.7)
        medium_competition = sum(1 for d in domain_scores if 0.3 <= d.market_saturation <= 0.7)
        low_competition = sum(1 for d in domain_scores if d.market_saturation < 0.3)
        
        total = len(domain_scores)
        
        return {
            'high_competition_percentage': (high_competition / total * 100) if total > 0 else 0,
            'medium_competition_percentage': (medium_competition / total * 100) if total > 0 else 0,
            'low_competition_percentage': (low_competition / total * 100) if total > 0 else 0,
            'best_opportunities': [
                d.domain for d in domain_scores
                if d.market_saturation < 0.3 and d.overall_score > 70
            ][:10]
        }
    
    def _calculate_irr(self, domain: DomainScore) -> float:
        """Calculate Internal Rate of Return"""
        # Simplified IRR calculation
        months = domain.time_to_profit
        initial_investment = domain.predicted_value * 0.1  # Assume 10% of value as cost
        final_value = domain.predicted_value
        
        if months == 0 or initial_investment == 0:
            return 0
        
        # Monthly IRR
        monthly_irr = (final_value / initial_investment) ** (1 / months) - 1
        
        # Annualize
        annual_irr = (1 + monthly_irr) ** 12 - 1
        
        return annual_irr * 100


class PitchDeckGenerator:
    """Generate investment pitch decks"""
    
    def __init__(self):
        self.sections = []
    
    def add_cover_slide(self, title: str, subtitle: str):
        """Add cover slide"""
        self.sections.append({
            'type': 'cover',
            'title': title,
            'subtitle': subtitle,
            'date': datetime.now().strftime('%B %Y')
        })
    
    def add_opportunity_slide(self, domain: DomainScore):
        """Add opportunity overview slide"""
        self.sections.append({
            'type': 'opportunity',
            'domain': domain.domain,
            'value': domain.predicted_value,
            'roi': domain.roi_projection,
            'grade': domain.investment_grade,
            'key_points': [
                f"Investment Grade: {domain.investment_grade}",
                f"Predicted Value: ${domain.predicted_value:,.0f}",
                f"ROI Projection: {domain.roi_projection:.0f}%",
                f"Time to Profit: {domain.time_to_profit} months"
            ]
        })
    
    def add_market_analysis_slide(self, trend: TrendPrediction):
        """Add market analysis slide"""
        self.sections.append({
            'type': 'market',
            'trend': trend.term,
            'current_momentum': trend.current_momentum,
            'predicted_momentum': trend.predicted_momentum,
            'growth_potential': trend.growth_potential,
            'industries': trend.metadata.get('industries', [])
        })
    
    def add_financial_projections_slide(self, domain: DomainScore):
        """Add financial projections slide"""
        # Calculate monthly projections
        months = list(range(0, 25))
        values = []
        
        initial_value = domain.predicted_value * 0.5
        growth_rate = 0.05  # 5% monthly growth
        
        for month in months:
            value = initial_value * ((1 + growth_rate) ** month)
            values.append(value)
        
        self.sections.append({
            'type': 'financials',
            'months': months,
            'values': values,
            'initial_investment': initial_value,
            'target_exit': domain.predicted_value * 2.5,
            'break_even': domain.time_to_profit
        })
    
    def add_exit_strategy_slide(self, strategies: List[Dict]):
        """Add exit strategy slide"""
        self.sections.append({
            'type': 'exit',
            'strategies': strategies
        })
    
    def generate_html(self) -> str:
        """Generate HTML pitch deck"""
        html = []
        html.append('<div class="pitch-deck">')
        
        for section in self.sections:
            if section['type'] == 'cover':
                html.append(f'''
                <div class="slide cover-slide">
                    <h1>{section["title"]}</h1>
                    <h2>{section["subtitle"]}</h2>
                    <p class="date">{section["date"]}</p>
                </div>
                ''')
            
            elif section['type'] == 'opportunity':
                html.append(f'''
                <div class="slide opportunity-slide">
                    <h2>Investment Opportunity</h2>
                    <h1 class="domain">{section["domain"]}</h1>
                    <div class="metrics">
                        <div class="metric">
                            <span class="label">Predicted Value</span>
                            <span class="value">${section["value"]:,.0f}</span>
                        </div>
                        <div class="metric">
                            <span class="label">ROI Projection</span>
                            <span class="value">{section["roi"]:.0f}%</span>
                        </div>
                        <div class="metric">
                            <span class="label">Investment Grade</span>
                            <span class="value">{section["grade"]}</span>
                        </div>
                    </div>
                </div>
                ''')
            
            elif section['type'] == 'market':
                html.append(f'''
                <div class="slide market-slide">
                    <h2>Market Analysis: {section["trend"]}</h2>
                    <div class="momentum-chart">
                        <div class="bar current" style="height: {section["current_momentum"]*100}%">
                            <span>Current: {section["current_momentum"]:.1%}</span>
                        </div>
                        <div class="bar predicted" style="height: {section["predicted_momentum"]*100}%">
                            <span>Predicted: {section["predicted_momentum"]:.1%}</span>
                        </div>
                    </div>
                    <p class="growth">Growth Potential: {section["growth_potential"]:.1%}</p>
                </div>
                ''')
        
        html.append('</div>')
        
        return '\n'.join(html)