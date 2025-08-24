"""Main entry point for Domain Radar system"""

import asyncio
import argparse
from typing import List
import sys
from pathlib import Path

from loguru import logger
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn

from .config import settings
from .trends.engine import TrendEngine
from .generation.engine import NameGenerationEngine
from .availability.engine import AvailabilityEngine
from .monitoring.alerts import setup_alert_manager, AlertTemplates
from .scoring.engine import ScoringEngine


console = Console()


class DomainRadar:
    """Main Domain Radar application"""
    
    def __init__(self):
        self.trend_engine = TrendEngine()
        self.name_generator = NameGenerationEngine()
        self.availability_engine = AvailabilityEngine()
        self.scoring_engine = ScoringEngine()
        self.alert_manager = setup_alert_manager()  # Will use free APIs if configured
        
        # Configure logging
        logger.remove()
        logger.add(
            sys.stderr,
            format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
            level=settings.log_level
        )
        
        if settings.log_file_path:
            logger.add(
                settings.log_file_path,
                rotation="100 MB",
                retention="7 days",
                format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{line} - {message}"
            )
    
    async def scan(self,
                   seeds: List[str],
                   tlds: List[str],
                   max_names: int = 100) -> List[dict]:
        """
        Complete domain scanning pipeline
        
        Args:
            seeds: Seed terms for trend analysis
            tlds: TLDs to check
            max_names: Maximum names to generate
        
        Returns:
            List of domain opportunities
        """
        results = []
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            
            # Step 1: Analyze trends
            task = progress.add_task("Analyzing trends...", total=None)
            trends = await self.trend_engine.analyze_trends(
                seeds,
                discover_new=True,
                max_terms=20
            )
            progress.update(task, completed=True)
            
            console.print(f"\n[green]✓[/green] Found {len(trends)} trending terms")
            
            # Step 2: Generate names
            task = progress.add_task("Generating names...", total=None)
            source_terms = [t.term for t in trends[:10]]  # Top 10 trends
            generated_names = self.name_generator.generate_names(
                source_terms,
                target_count=max_names,
                min_quality_score=0.5
            )
            progress.update(task, completed=True)
            
            console.print(f"[green]✓[/green] Generated {len(generated_names)} quality names")
            
            # Step 3: Check availability (smart checking if free APIs enabled)
            task = progress.add_task("Checking availability...", total=None)
            name_strings = [n.name for n in generated_names[:50]]  # Top 50 names
            
            if settings.use_free_apis_only:
                # Use smart checking: free APIs first, then paid for high-scoring names
                console.print("[yellow]Using smart checking mode (free APIs first)[/yellow]")
                
                # Create scoring function based on name quality
                name_scores = {n.name: n.quality_score for n in generated_names[:50]}
                scoring_func = lambda name: name_scores.get(name, 0.5)
                
                availability_reports = await self.availability_engine.smart_check_availability(
                    name_strings,
                    scoring_function=scoring_func,
                    min_score_for_paid_check=settings.smart_checking_threshold
                )
            else:
                # Normal checking with paid APIs
                availability_reports = await self.availability_engine.check_availability(
                    name_strings,
                    tlds=tlds,
                    social_platforms=["twitter", "instagram", "github"],
                    detailed=True
                )
            
            progress.update(task, completed=True)
            
            console.print(f"[green]✓[/green] Checked {len(availability_reports)} names")
            
            # Combine results
            for name_obj in generated_names[:50]:
                if name_obj.name in availability_reports:
                    report = availability_reports[name_obj.name]
                    
                    # Find the trend this name came from
                    trend = next((t for t in trends if t.term == name_obj.source_term), None)
                    
                    result = {
                        "name": name_obj.name,
                        "source_term": name_obj.source_term,
                        "generation_strategy": name_obj.strategy,
                        "quality_score": name_obj.quality_score,
                        "trend_momentum": trend.current_momentum if trend else 0,
                        "predicted_momentum": trend.predicted_momentum if trend else 0,
                        "availability_score": report.overall_availability,
                        "investment_score": report.investment_score,
                        "available_domains": report.best_available_domains,
                        "available_social": report.best_available_social,
                        "recommendations": report.recommendations
                    }
                    
                    results.append(result)
        
        # Sort by investment score
        results.sort(key=lambda x: x["investment_score"], reverse=True)
        
        # Send alerts for high-value opportunities
        high_value_results = [r for r in results if r["investment_score"] >= 0.85]
        if high_value_results and self.alert_manager:
            # Prepare domain list
            domains = []
            total_value = 0
            
            for result in high_value_results[:10]:
                domain = f"{result['name']}.com" if ".com" in result.get("available_domains", []) else f"{result['name']}{result.get('available_domains', ['.io'])[0]}"
                domains.append(domain)
                # Estimate value based on score
                total_value += result["investment_score"] * 10000  # Rough estimate
            
            # Send high-value opportunity alert
            alert_data = AlertTemplates.high_value_opportunity(domains, total_value)
            await self.alert_manager.send_alert(**alert_data)
            
            # Send individual alerts for top 3
            for result in high_value_results[:3]:
                domain = f"{result['name']}.com" if ".com" in result.get("available_domains", []) else f"{result['name']}{result.get('available_domains', ['.io'])[0]}"
                value = result["investment_score"] * 10000
                
                alert_data = AlertTemplates.domain_available(
                    domain=domain,
                    score=result["investment_score"] * 100,
                    value=value
                )
                await self.alert_manager.send_alert(**alert_data)
        
        return results
    
    def display_results(self, results: List[dict], top_n: int = 10):
        """Display results in a nice table"""
        table = Table(title=f"Top {top_n} Domain Opportunities")
        
        table.add_column("Name", style="cyan", no_wrap=True)
        table.add_column("Score", style="magenta")
        table.add_column("Domains", style="green")
        table.add_column("Social", style="blue")
        table.add_column("Trend", style="yellow")
        
        for result in results[:top_n]:
            domains = ", ".join(result["available_domains"][:3])
            social = ", ".join(result["available_social"][:3])
            trend = f"{result['trend_momentum']:.1%} → {result['predicted_momentum']:.1%}"
            
            table.add_row(
                result["name"],
                f"{result['investment_score']:.2f}",
                domains or "None",
                social or "None",
                trend
            )
        
        console.print("\n")
        console.print(table)
        
        # Print top recommendations
        if results:
            console.print("\n[bold]Top Recommendations:[/bold]")
            for i, result in enumerate(results[:3], 1):
                console.print(f"\n{i}. [bold cyan]{result['name']}[/bold cyan]")
                for rec in result["recommendations"][:3]:
                    console.print(f"   {rec}")


async def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Elite Domain & Trademark Radar - Find premium domains before others"
    )
    
    parser.add_argument(
        "--seeds",
        type=str,
        default="artificial intelligence, quantum computing, sustainable tech",
        help="Comma-separated seed terms"
    )
    
    parser.add_argument(
        "--tlds",
        nargs="+",
        default=[".com", ".ai", ".io", ".dev", ".tech", ".app"],
        help="TLDs to check"
    )
    
    parser.add_argument(
        "--max-names",
        type=int,
        default=100,
        help="Maximum names to generate"
    )
    
    parser.add_argument(
        "--top",
        type=int,
        default=10,
        help="Number of top results to display"
    )
    
    parser.add_argument(
        "--export",
        type=str,
        help="Export results to file (CSV or JSON)"
    )
    
    args = parser.parse_args()
    
    # Parse seed terms
    seed_terms = [s.strip() for s in args.seeds.split(",") if s.strip()]
    
    # Ensure TLDs start with dot
    tlds = [tld if tld.startswith(".") else f".{tld}" for tld in args.tlds]
    
    # Header
    console.print("\n[bold cyan]🚀 Elite Domain & Trademark Radar[/bold cyan]")
    console.print(f"[dim]Analyzing trends: {', '.join(seed_terms)}[/dim]\n")
    
    # Run scan
    radar = DomainRadar()
    
    try:
        results = await radar.scan(seed_terms, tlds, args.max_names)
        
        # Display results
        radar.display_results(results, args.top)
        
        # Export if requested
        if args.export:
            # TODO: Implement export functionality
            console.print(f"\n[yellow]Export to {args.export} not yet implemented[/yellow]")
        
        # Summary
        console.print(f"\n[green]✨ Found {len(results)} total opportunities[/green]")
        
        high_value = sum(1 for r in results if r["investment_score"] >= 0.8)
        if high_value > 0:
            console.print(f"[bold green]🎯 {high_value} HIGH VALUE opportunities - ACT FAST![/bold green]")
    
    except KeyboardInterrupt:
        console.print("\n[yellow]Scan interrupted by user[/yellow]")
        return 1
    
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")
        logger.exception("Scan failed")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))