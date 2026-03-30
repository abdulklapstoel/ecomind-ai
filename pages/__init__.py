"""
EcoMind AI Pages Package
"""

__version__ = "1.0.0"
__author__ = "EcoMind Team"

# Import commonly used functions for convenience from utils
from utils.db import init_db
from utils.storage import _get_guest_user_id, get_chat_history_db_wrapper
from utils.ai import ask_ai
from utils.navbar import render_navbar
from utils.styles import apply_styles

__all__ = [
    'init_db',
    '_get_guest_user_id',
    'get_chat_history_db_wrapper',
    'ask_ai',
    'render_navbar',
    'apply_styles',
]
