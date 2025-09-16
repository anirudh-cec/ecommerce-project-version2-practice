"""
ETL Module

This module provides Extract, Transform, Load functionality for the production assistant package.
Includes data scraping and data ingestion capabilities.
"""

from .data_scrapper import FlipkartScraper
from .data_ingestion import DataIngestion

__all__ = ["FlipkartScraper", "DataIngestion"]
