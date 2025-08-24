"""Trend detection and prediction modules"""

from .engine import TrendEngine
from .sources import *
from .predictor import TrendPredictor

__all__ = ["TrendEngine", "TrendPredictor"]