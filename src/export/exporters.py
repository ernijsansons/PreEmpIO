"""Export functionality for domain data"""

import csv
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd
import xlsxwriter
from loguru import logger
from jinja2 import Template

from ..scoring.models import DomainScore, PortfolioAnalysis
from ..availability.engine import AvailabilityReport


class BaseExporter:
    """Base class for exporters"""
    
    def __init__(self, output_dir: Path = None):
        self.output_dir = output_dir or Path("output")
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def _generate_filename(self, prefix: str, extension: str) -> Path:
        """Generate timestamp-based filename"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{prefix}_{timestamp}.{extension}"
        return self.output_dir / filename


class CSVExporter(BaseExporter):
    """Export data to CSV format"""
    
    def export_domains(self, 
                      domain_scores: List[DomainScore],
                      filename: Optional[str] = None) -> Path:
        """Export domain scores to CSV"""
        filepath = filename or self._generate_filename("domain_scores", "csv")
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            fieldnames = [
                'domain', 'overall_score', 'investment_grade',
                'market_score', 'brand_score', 'technical_score', 'risk_score',
                'predicted_value', 'roi_projection', 'time_to_profit',
                'trademark_risk', 'market_saturation', 'recommended_action'
            ]
            
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            
            for score in domain_scores:
                row = {
                    'domain': score.domain,
                    'overall_score': f"{score.overall_score:.2f}",
                    'investment_grade': score.investment_grade,
                    'market_score': f"{score.market_score:.2f}",
                    'brand_score': f"{score.brand_score:.2f}",
                    'technical_score': f"{score.technical_score:.2f}",
                    'risk_score': f"{score.risk_score:.2f}",
                    'predicted_value': f"${score.predicted_value:,.2f}",
                    'roi_projection': f"{score.roi_projection:.1f}%",
                    'time_to_profit': f"{score.time_to_profit} months",
                    'trademark_risk': f"{score.trademark_risk:.2f}",
                    'market_saturation': f"{score.market_saturation:.2f}",
                    'recommended_action': score.recommended_actions[0] if score.recommended_actions else ""
                }
                writer.writerow(row)
        
        logger.info(f"Exported {len(domain_scores)} domains to {filepath}")
        return filepath
    
    def export_availability(self,
                          availability_reports: Dict[str, AvailabilityReport],
                          filename: Optional[str] = None) -> Path:
        """Export availability data to CSV"""
        filepath = filename or self._generate_filename("availability", "csv")
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            fieldnames = [
                'name', 'overall_availability', 'investment_score',
                'com_available', 'ai_available', 'io_available',
                'twitter_available', 'instagram_available', 'github_available',
                'best_domains', 'best_social', 'recommendation'
            ]
            
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            
            for name, report in availability_reports.items():
                row = {
                    'name': name,
                    'overall_availability': f"{report.overall_availability:.2f}",
                    'investment_score': f"{report.investment_score:.2f}",
                    'com_available': report.domains.get('.com', {}).available if '.com' in report.domains else 'N/A',
                    'ai_available': report.domains.get('.ai', {}).available if '.ai' in report.domains else 'N/A',
                    'io_available': report.domains.get('.io', {}).available if '.io' in report.domains else 'N/A',
                    'twitter_available': report.social.get('twitter', {}).available if 'twitter' in report.social else 'N/A',
                    'instagram_available': report.social.get('instagram', {}).available if 'instagram' in report.social else 'N/A',
                    'github_available': report.social.get('github', {}).available if 'github' in report.social else 'N/A',
                    'best_domains': ', '.join(report.best_available_domains[:3]),
                    'best_social': ', '.join(report.best_available_social[:3]),
                    'recommendation': report.recommendations[0] if report.recommendations else ""
                }
                writer.writerow(row)
        
        logger.info(f"Exported {len(availability_reports)} availability reports to {filepath}")
        return filepath


class JSONExporter(BaseExporter):
    """Export data to JSON format"""
    
    def export_domains(self,
                      domain_scores: List[DomainScore],
                      filename: Optional[str] = None) -> Path:
        """Export domain scores to JSON"""
        filepath = filename or self._generate_filename("domain_scores", "json")
        
        data = []
        for score in domain_scores:
            data.append({
                'domain': score.domain,
                'scores': {
                    'overall': score.overall_score,
                    'market': score.market_score,
                    'brand': score.brand_score,
                    'technical': score.technical_score,
                    'risk': score.risk_score
                },
                'investment': {
                    'grade': score.investment_grade,
                    'predicted_value': score.predicted_value,
                    'confidence_interval': {
                        'low': score.confidence_interval[0],
                        'high': score.confidence_interval[1]
                    },
                    'roi_projection': score.roi_projection,
                    'time_to_profit': score.time_to_profit
                },
                'risk_factors': {
                    'trademark_risk': score.trademark_risk,
                    'market_saturation': score.market_saturation,
                    'technical_issues': score.technical_issues
                },
                'recommendations': score.recommended_actions,
                'similar_domains': score.similar_domains,
                'metadata': {
                    'scored_at': score.scored_at.isoformat(),
                    'model_version': score.model_version
                }
            })
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Exported {len(domain_scores)} domains to {filepath}")
        return filepath
    
    def export_portfolio(self,
                        portfolio: PortfolioAnalysis,
                        filename: Optional[str] = None) -> Path:
        """Export portfolio analysis to JSON"""
        filepath = filename or self._generate_filename("portfolio_analysis", "json")
        
        data = {
            'overview': {
                'total_domains': portfolio.total_domains,
                'total_value': portfolio.total_value,
                'total_cost': portfolio.total_cost,
                'total_profit': portfolio.total_profit,
                'profit_margin': portfolio.profit_margin
            },
            'metrics': {
                'average_score': portfolio.average_score,
                'risk_score': portfolio.risk_score,
                'diversification_score': portfolio.diversification_score,
                'liquidity_score': portfolio.liquidity_score
            },
            'performance': {
                'current_roi': portfolio.current_roi,
                'projected_annual_return': portfolio.projected_annual_return,
                'sharpe_ratio': portfolio.sharpe_ratio
            },
            'composition': {
                'grade_distribution': portfolio.grade_distribution,
                'tld_distribution': portfolio.tld_distribution,
                'industry_distribution': portfolio.industry_distribution
            },
            'recommendations': {
                'rebalancing': portfolio.rebalancing_suggestions,
                'sell_candidates': portfolio.sell_candidates,
                'buy_opportunities': portfolio.buy_opportunities
            }
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
        
        logger.info(f"Exported portfolio analysis to {filepath}")
        return filepath


class ExcelExporter(BaseExporter):
    """Export data to Excel format with formatting"""
    
    def export_comprehensive_report(self,
                                  domain_scores: List[DomainScore],
                                  availability_reports: Dict[str, AvailabilityReport],
                                  portfolio: Optional[PortfolioAnalysis] = None,
                                  filename: Optional[str] = None) -> Path:
        """Export comprehensive Excel report with multiple sheets"""
        filepath = filename or self._generate_filename("domain_report", "xlsx")
        
        with pd.ExcelWriter(filepath, engine='xlsxwriter') as writer:
            workbook = writer.book
            
            # Define formats
            header_format = workbook.add_format({
                'bold': True,
                'bg_color': '#4472C4',
                'font_color': 'white',
                'align': 'center',
                'valign': 'vcenter',
                'border': 1
            })
            
            money_format = workbook.add_format({'num_format': '$#,##0.00'})
            percent_format = workbook.add_format({'num_format': '0.0%'})
            score_format = workbook.add_format({'num_format': '0.00'})
            
            # Color scales for scores
            high_score_format = workbook.add_format({'bg_color': '#C6EFCE'})
            medium_score_format = workbook.add_format({'bg_color': '#FFEB9C'})
            low_score_format = workbook.add_format({'bg_color': '#FFC7CE'})
            
            # Sheet 1: Domain Scores
            self._write_domain_scores_sheet(writer, domain_scores, header_format, 
                                          money_format, percent_format, score_format)
            
            # Sheet 2: Availability
            self._write_availability_sheet(writer, availability_reports, header_format)
            
            # Sheet 3: Portfolio Analysis
            if portfolio:
                self._write_portfolio_sheet(writer, portfolio, header_format, 
                                          money_format, percent_format)
            
            # Sheet 4: Investment Summary
            self._write_investment_summary(writer, domain_scores, header_format,
                                         money_format, high_score_format)
        
        logger.info(f"Exported comprehensive report to {filepath}")
        return filepath
    
    def _write_domain_scores_sheet(self, writer, domain_scores, header_format,
                                 money_format, percent_format, score_format):
        """Write domain scores sheet"""
        df_data = []
        
        for score in domain_scores:
            df_data.append({
                'Domain': score.domain,
                'Overall Score': score.overall_score,
                'Grade': score.investment_grade,
                'Market Score': score.market_score,
                'Brand Score': score.brand_score,
                'Technical Score': score.technical_score,
                'Risk Score': score.risk_score,
                'Predicted Value': score.predicted_value,
                'ROI Projection': score.roi_projection / 100,
                'Months to Profit': score.time_to_profit,
                'Action': score.recommended_actions[0][:50] if score.recommended_actions else ""
            })
        
        df = pd.DataFrame(df_data)
        df.to_excel(writer, sheet_name='Domain Scores', index=False)
        
        # Format the worksheet
        worksheet = writer.sheets['Domain Scores']
        
        # Set column widths
        worksheet.set_column('A:A', 30)  # Domain
        worksheet.set_column('B:G', 12)  # Scores
        worksheet.set_column('H:H', 15)  # Value
        worksheet.set_column('I:I', 12)  # ROI
        worksheet.set_column('J:J', 15)  # Months
        worksheet.set_column('K:K', 50)  # Action
        
        # Apply conditional formatting
        worksheet.conditional_format('B2:B1000', {
            'type': '3_color_scale',
            'min_color': '#F8696B',
            'mid_color': '#FFEB84',
            'max_color': '#63BE7B'
        })
    
    def _write_availability_sheet(self, writer, availability_reports, header_format):
        """Write availability sheet"""
        df_data = []
        
        for name, report in availability_reports.items():
            df_data.append({
                'Name': name,
                'Availability Score': report.overall_availability,
                'Investment Score': report.investment_score,
                '.com': '✓' if report.domains.get('.com', {}).available else '✗',
                '.ai': '✓' if report.domains.get('.ai', {}).available else '✗',
                '.io': '✓' if report.domains.get('.io', {}).available else '✗',
                'Twitter': '✓' if report.social.get('twitter', {}).available else '✗',
                'Instagram': '✓' if report.social.get('instagram', {}).available else '✗',
                'GitHub': '✓' if report.social.get('github', {}).available else '✗',
                'Recommendation': report.recommendations[0][:100] if report.recommendations else ""
            })
        
        df = pd.DataFrame(df_data)
        df.to_excel(writer, sheet_name='Availability', index=False)
        
        worksheet = writer.sheets['Availability']
        worksheet.set_column('A:A', 30)
        worksheet.set_column('B:C', 15)
        worksheet.set_column('D:I', 10)
        worksheet.set_column('J:J', 50)
    
    def _write_portfolio_sheet(self, writer, portfolio, header_format,
                             money_format, percent_format):
        """Write portfolio analysis sheet"""
        # Overview section
        overview_data = [
            ['Portfolio Overview', ''],
            ['Total Domains', portfolio.total_domains],
            ['Total Value', portfolio.total_value],
            ['Total Cost', portfolio.total_cost],
            ['Total Profit', portfolio.total_profit],
            ['Profit Margin', portfolio.profit_margin / 100],
            ['', ''],
            ['Performance Metrics', ''],
            ['Average Score', portfolio.average_score],
            ['Risk Score', portfolio.risk_score],
            ['Diversification', portfolio.diversification_score],
            ['Liquidity', portfolio.liquidity_score],
            ['Current ROI', portfolio.current_roi / 100],
            ['Projected Return', portfolio.projected_annual_return / 100],
            ['Sharpe Ratio', portfolio.sharpe_ratio]
        ]
        
        df = pd.DataFrame(overview_data, columns=['Metric', 'Value'])
        df.to_excel(writer, sheet_name='Portfolio Analysis', index=False)
        
        worksheet = writer.sheets['Portfolio Analysis']
        worksheet.set_column('A:A', 25)
        worksheet.set_column('B:B', 20)
    
    def _write_investment_summary(self, writer, domain_scores, header_format,
                                money_format, high_score_format):
        """Write investment summary sheet"""
        # Top opportunities
        top_domains = sorted(domain_scores, key=lambda x: x.overall_score, reverse=True)[:20]
        
        df_data = []
        for i, score in enumerate(top_domains, 1):
            df_data.append({
                'Rank': i,
                'Domain': score.domain,
                'Score': score.overall_score,
                'Grade': score.investment_grade,
                'Value': score.predicted_value,
                'ROI %': score.roi_projection,
                'Priority': 'HIGH' if score.overall_score >= 80 else 'MEDIUM' if score.overall_score >= 60 else 'LOW'
            })
        
        df = pd.DataFrame(df_data)
        df.to_excel(writer, sheet_name='Top Opportunities', index=False)
        
        worksheet = writer.sheets['Top Opportunities']
        worksheet.set_column('A:A', 8)
        worksheet.set_column('B:B', 30)
        worksheet.set_column('C:D', 10)
        worksheet.set_column('E:F', 15)
        worksheet.set_column('G:G', 10)


class PDFExporter(BaseExporter):
    """Export data to PDF format (placeholder for full implementation)"""
    
    def export_investment_report(self,
                               domain_scores: List[DomainScore],
                               portfolio: PortfolioAnalysis,
                               filename: Optional[str] = None) -> Path:
        """Export investment-grade PDF report"""
        # This would use reportlab or weasyprint for PDF generation
        # For now, create a markdown report that can be converted to PDF
        
        filepath = filename or self._generate_filename("investment_report", "md")
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("# Domain Investment Report\n\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            # Executive Summary
            f.write("## Executive Summary\n\n")
            f.write(f"- **Total Portfolio Value**: ${portfolio.total_value:,.2f}\n")
            f.write(f"- **Current ROI**: {portfolio.current_roi:.1f}%\n")
            f.write(f"- **Projected Annual Return**: {portfolio.projected_annual_return:.1f}%\n")
            f.write(f"- **Portfolio Risk Score**: {portfolio.risk_score:.1f}/100\n\n")
            
            # Top Opportunities
            f.write("## Top Investment Opportunities\n\n")
            top_domains = sorted(domain_scores, key=lambda x: x.overall_score, reverse=True)[:10]
            
            for i, score in enumerate(top_domains, 1):
                f.write(f"### {i}. {score.domain}\n")
                f.write(f"- **Investment Grade**: {score.investment_grade}\n")
                f.write(f"- **Predicted Value**: ${score.predicted_value:,.2f}\n")
                f.write(f"- **ROI Projection**: {score.roi_projection:.1f}%\n")
                f.write(f"- **Time to Profit**: {score.time_to_profit} months\n")
                f.write(f"- **Recommendation**: {score.recommended_actions[0] if score.recommended_actions else 'Hold'}\n\n")
            
            # Portfolio Composition
            f.write("## Portfolio Composition\n\n")
            f.write("### Grade Distribution\n")
            for grade, count in sorted(portfolio.grade_distribution.items()):
                f.write(f"- {grade}: {count} domains\n")
            
            f.write("\n### TLD Distribution\n")
            for tld, count in sorted(portfolio.tld_distribution.items(), key=lambda x: x[1], reverse=True):
                f.write(f"- {tld}: {count} domains\n")
            
            # Recommendations
            f.write("\n## Strategic Recommendations\n\n")
            for suggestion in portfolio.rebalancing_suggestions[:5]:
                f.write(f"- **{suggestion['action'].replace('_', ' ').title()}**: {suggestion['recommendation']}\n")
        
        logger.info(f"Exported investment report to {filepath}")
        return filepath