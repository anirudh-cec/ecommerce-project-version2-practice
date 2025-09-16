"""
Production Assistant Package

This package contains modules for production-level e-commerce operations including
logging, configuration management, custom exception handling, ETL operations,
prompt templates, and retrieval functionality.
"""

__version__ = "1.0.0"
__author__ = "Anirudh"

# Import main components for easier access
from .logger.custom_logger import CustomLogger
from .exception.custom_exception import ProductAssistantException
from .etl import FlipkartScraper, DataIngestion
from .utils import ModelLoader, load_config
# Import empty submodules for package structure
from . import prompt_library
from . import retriever

# Create global logger instance
_global_logger = CustomLogger().get_logger(__name__)
GLOBAL_LOGGER = _global_logger

__all__ = [
    "CustomLogger",
    "ProductAssistantException", 
    "FlipkartScraper",
    "DataIngestion",
    "ModelLoader",
    "load_config",
    "GLOBAL_LOGGER",
    "prompt_library",
    "retriever"
]
