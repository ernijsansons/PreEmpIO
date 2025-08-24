"""Tests for trend intelligence system"""

import asyncio
from datetime import datetime, timedelta
from unittest.mock import AsyncMock, Mock, patch

import pytest

from src.trends.base import TrendSignal, TrendPrediction
from src.trends.engine import TrendEngine
from src.trends.predictor import TrendPredictor
from src.trends.sources import GitHubTrendSource, HackerNewsTrendSource


class TestTrendSignal:
    """Test TrendSignal dataclass"""
    
    def test_trend_signal_creation(self):
        """Test creating a trend signal"""
        signal = TrendSignal(
            term="artificial intelligence",
            score=0.8,
            source="GitHub",
            timestamp=datetime.utcnow()
        )
        
        assert signal.term == "artificial intelligence"
        assert signal.score == 0.8
        assert signal.source == "GitHub"
        assert signal.confidence == 1.0
        assert signal.metadata == {}
    
    def test_trend_signal_score_bounds(self):
        """Test that scores are bounded to 0-1"""
        signal1 = TrendSignal("test", 1.5, "test", datetime.utcnow())
        assert signal1.score == 1.0
        
        signal2 = TrendSignal("test", -0.5, "test", datetime.utcnow())
        assert signal2.score == 0.0


class TestTrendPrediction:
    """Test TrendPrediction dataclass"""
    
    def test_trend_prediction_creation(self):
        """Test creating a trend prediction"""
        signals = [
            TrendSignal("ai", 0.7, "GitHub", datetime.utcnow()),
            TrendSignal("ai", 0.8, "HackerNews", datetime.utcnow())
        ]
        
        prediction = TrendPrediction(
            term="ai",
            current_momentum=0.75,
            predicted_momentum=0.9,
            confidence=0.8,
            signals=signals
        )
        
        assert prediction.term == "ai"
        assert prediction.current_momentum == 0.75
        assert prediction.predicted_momentum == 0.9
        assert prediction.confidence == 0.8
        assert len(prediction.signals) == 2
    
    def test_growth_potential_calculation(self):
        """Test growth potential calculation"""
        prediction1 = TrendPrediction("test", 0.3, 0.7, 0.8, [])
        expected_potential = (0.7 - 0.3) / (1.0 - 0.3)
        assert abs(prediction1.growth_potential - expected_potential) < 0.01
        
        # No growth case
        prediction2 = TrendPrediction("test", 0.7, 0.7, 0.8, [])
        assert prediction2.growth_potential == 0.0
        
        # Declining case
        prediction3 = TrendPrediction("test", 0.7, 0.5, 0.8, [])
        assert prediction3.growth_potential == 0.0
    
    def test_investment_score_calculation(self):
        """Test investment score calculation"""
        prediction = TrendPrediction("test", 0.3, 0.8, 0.9, [])
        score = prediction.investment_score
        
        # Check score is in valid range
        assert 0 <= score <= 1
        
        # Check components contribute correctly
        expected = (
            0.3 * 0.8 +  # predicted momentum
            0.3 * prediction.growth_potential +
            0.2 * 0.9 +  # confidence
            0.2 * (1.0 - 0.3)  # undiscovered bonus
        )
        assert abs(score - expected) < 0.01


class TestGitHubTrendSource:
    """Test GitHub trend source"""
    
    @pytest.mark.asyncio
    async def test_fetch_signals_success(self):
        """Test successful signal fetching"""
        source = GitHubTrendSource()
        
        # Mock the network client
        mock_response = {
            "total_count": 100,
            "items": [
                {
                    "stargazers_count": 1000,
                    "updated_at": datetime.utcnow().isoformat(),
                    "full_name": "test/repo"
                }
            ]
        }
        
        with patch('src.trends.sources.AsyncNetworkClient') as mock_client_class:
            mock_client = mock_client_class.return_value.__aenter__.return_value
            mock_client.get = AsyncMock(return_value=mock_response)
            
            signals = await source.fetch_signals(["artificial intelligence"])
            
            assert len(signals) == 1
            assert signals[0].term == "artificial intelligence"
            assert signals[0].source == "GitHub"
            assert 0 <= signals[0].score <= 1
    
    @pytest.mark.asyncio
    async def test_discover_trends(self):
        """Test trend discovery"""
        source = GitHubTrendSource()
        
        # Mock trending API response
        mock_trending = [
            {"repo": "ai-toolkit", "desc": "Machine learning tools"},
            {"repo": "quantum-sim", "desc": "Quantum computing simulator"}
        ]
        
        with patch('src.trends.sources.AsyncNetworkClient') as mock_client_class:
            mock_client = mock_client_class.return_value.__aenter__.return_value
            mock_client.get = AsyncMock(return_value=mock_trending)
            
            discovered = await source.discover_trends(["ai"], limit=10)
            
            # Should extract some keywords
            assert len(discovered) > 0
            assert all(isinstance(term, str) for term in discovered)
    
    def test_keyword_extraction(self):
        """Test keyword extraction"""
        source = GitHubTrendSource()
        
        text = "This is an AI machine learning toolkit for developers"
        keywords = source._extract_keywords(text)
        
        assert "machine" in keywords
        assert "learning" in keywords
        assert "toolkit" in keywords or "developers" in keywords
        assert "this" not in keywords  # Stopword
    
    def test_term_validation(self):
        """Test term validation for domains"""
        source = GitHubTrendSource()
        
        assert source._is_valid_term("ai-tools")
        assert source._is_valid_term("machinelearning")
        assert not source._is_valid_term("ai_tools")  # Underscore
        assert not source._is_valid_term("-ai")  # Leading hyphen
        assert not source._is_valid_term("ai-")  # Trailing hyphen
        assert not source._is_valid_term("a")  # Too short


class TestTrendPredictor:
    """Test trend prediction"""
    
    def test_current_momentum_calculation(self):
        """Test current momentum calculation"""
        predictor = TrendPredictor()
        
        # Create test signals
        now = datetime.utcnow()
        signals = [
            TrendSignal("ai", 0.8, "GitHub", now),
            TrendSignal("ai", 0.6, "HackerNews", now - timedelta(days=5)),
            TrendSignal("ai", 0.7, "Reddit", now - timedelta(days=10))
        ]
        
        momentum = predictor._calculate_current_momentum(signals)
        
        assert 0 <= momentum <= 1
        # Recent signal should have more weight
        assert momentum > 0.6
    
    def test_confidence_calculation(self):
        """Test confidence calculation"""
        predictor = TrendPredictor()
        
        signals = [
            TrendSignal("ai", 0.7, "GitHub", datetime.utcnow()),
            TrendSignal("ai", 0.75, "HackerNews", datetime.utcnow()),
            TrendSignal("ai", 0.72, "Reddit", datetime.utcnow())
        ]
        
        confidence = predictor._calculate_confidence(signals, 0.7, 0.85)
        
        assert 0 <= confidence <= 1
        # Multiple agreeing signals should give good confidence
        assert confidence > 0.6
    
    def test_industry_classification(self):
        """Test industry classification"""
        predictor = TrendPredictor()
        
        signals = [TrendSignal("quantum computing", 0.8, "ArXiv", datetime.utcnow())]
        
        industries = predictor._classify_industries("quantum computing", signals)
        
        assert "quantum" in industries
        
        # Test AI classification
        industries2 = predictor._classify_industries("machine learning", [])
        assert "ai" in industries2
    
    def test_growth_stage_classification(self):
        """Test growth stage classification"""
        predictor = TrendPredictor()
        
        # Low score signals = pre-emergence
        signals1 = [TrendSignal("test", 0.1, "test", datetime.utcnow())]
        stage1 = predictor._classify_growth_stage(signals1)
        assert stage1 == "pre_emergence"
        
        # High score = mature
        signals2 = [TrendSignal("test", 0.85, "test", datetime.utcnow())]
        stage2 = predictor._classify_growth_stage(signals2)
        assert stage2 in ["mature", "established"]


class TestTrendEngine:
    """Test main trend engine"""
    
    @pytest.mark.asyncio
    async def test_engine_initialization(self):
        """Test engine initialization"""
        engine = TrendEngine()
        
        assert len(engine.sources) >= 5  # Should have at least 5 sources
        assert engine.predictor is not None
    
    @pytest.mark.asyncio
    async def test_analyze_trends_basic(self):
        """Test basic trend analysis"""
        engine = TrendEngine()
        
        # Mock all sources
        for source in engine.sources:
            source.fetch_signals = AsyncMock(return_value=[
                TrendSignal("artificial intelligence", 0.7, source.name, datetime.utcnow())
            ])
            source.discover_trends = AsyncMock(return_value=["machine learning", "deep learning"])
        
        predictions = await engine.analyze_trends(
            ["artificial intelligence"],
            discover_new=True,
            max_terms=10
        )
        
        assert len(predictions) > 0
        assert all(isinstance(p, TrendPrediction) for p in predictions)
        
        # Check sorting by investment score
        scores = [p.investment_score for p in predictions]
        assert scores == sorted(scores, reverse=True)
    
    @pytest.mark.asyncio
    async def test_filter_predictions(self):
        """Test prediction filtering"""
        engine = TrendEngine()
        
        # Create test predictions
        good_pred = TrendPrediction(
            "test1",
            current_momentum=0.3,
            predicted_momentum=0.7,
            confidence=0.8,
            signals=[Mock(), Mock(), Mock()]  # 3 signals
        )
        
        low_confidence = TrendPrediction(
            "test2",
            current_momentum=0.3,
            predicted_momentum=0.7,
            confidence=0.2,  # Too low
            signals=[Mock(), Mock()]
        )
        
        no_growth = TrendPrediction(
            "test3",
            current_momentum=0.7,
            predicted_momentum=0.7,  # No growth
            confidence=0.8,
            signals=[Mock(), Mock()]
        )
        
        filtered = engine._filter_predictions([good_pred, low_confidence, no_growth])
        
        assert len(filtered) == 1
        assert filtered[0] == good_pred
    
    def test_term_validation(self):
        """Test term validation"""
        engine = TrendEngine()
        
        assert engine._is_valid_term("aitools")
        assert engine._is_valid_term("machine-learning")
        assert not engine._is_valid_term("a")  # Too short
        assert not engine._is_valid_term("a" * 25)  # Too long
        assert not engine._is_valid_term("the")  # Common word
        assert not engine._is_valid_term("test_underscore")  # Invalid chars
    
    @pytest.mark.asyncio
    async def test_trend_discovery(self):
        """Test trend discovery"""
        engine = TrendEngine()
        
        # Mock sources to return specific terms
        for source in engine.sources:
            source.discover_trends = AsyncMock(
                return_value=["quantum", "blockchain", "invalid_term!", "the"]
            )
        
        discovered = await engine._discover_trends(["ai"], limit=20)
        
        # Should filter out invalid terms
        assert "quantum" in discovered
        assert "blockchain" in discovered
        assert "invalid_term!" not in discovered
        assert "the" not in discovered
    
    def test_trend_summary(self):
        """Test trend summary generation"""
        engine = TrendEngine()
        
        predictions = [
            TrendPrediction(
                "ai",
                current_momentum=0.7,
                predicted_momentum=0.9,
                confidence=0.8,
                signals=[],
                metadata={"industries": ["ai", "tech"]}
            ),
            TrendPrediction(
                "quantum",
                current_momentum=0.2,
                predicted_momentum=0.6,
                confidence=0.7,
                signals=[],
                metadata={"industries": ["quantum", "tech"]}
            )
        ]
        
        summary = engine.get_trend_summary(predictions)
        
        assert summary["total_trends"] == 2
        assert 0 < summary["avg_current_momentum"] < 1
        assert summary["emerging_trends"] == 1  # quantum
        assert summary["hot_trends"] == 1  # ai
        
        # Check top industries
        top_industries = summary["top_industries"]
        assert len(top_industries) > 0
        assert top_industries[0][0] == "tech"  # Most common