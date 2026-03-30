"""
EcoMind AI Utils Package
"""

__version__ = "1.0.0"
__author__ = "EcoMind Team"

# Import commonly used functions for convenience
from .db import init_db
from .storage import _get_guest_user_id, get_chat_history_db_wrapper
from .ai import ask_ai
from .navbar import render_navbar
from .styles import apply_styles
from .constants import *
from .logger import setup_logging

__all__ = [
    'init_db',
    '_get_guest_user_id',
    'get_chat_history_db_wrapper',
    'ask_ai',
    'render_navbar',
    'apply_styles',
    'setup_logging',
]