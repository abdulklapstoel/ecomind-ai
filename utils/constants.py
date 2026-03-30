# Constants for EcoMind AI application

# Age range for users
AGE_MIN = 13
AGE_MAX = 100

# Transport options
TRANSPORT_OPTIONS = [
    "Auto (dagelijks)",
    "Auto (regelmatig)",
    "Openbaar vervoer",
    "Fiets/Elektrische fiets",
    "Lopen",
    "Geen vervoer nodig"
]

# Food options
VOEDING_OPTIONS = [
    "Veel vlees (dagelijks)",
    "Soms vlees (1-3x per week)",
    "Vegetarisch",
    "Veganistisch",
    "Lokale/Seizoens producten",
    "Biologisch"
]

# Energy options
ENERGIE_OPTIONS = [
    "Elektriciteit van fossiele brandstoffen",
    "Mix van fossiel en duurzaam",
    "100% duurzaam (zon/wind/water)",
    "Geen elektriciteit nodig"
]

# Budget options
BUDGET_OPTIONS = [
    "€0-500 per maand",
    "€500-1000 per maand",
    "€1000-2000 per maand",
    "€2000+ per maand",
    "Geen budget restricties"
]

# Housing options
WONING_OPTIONS = [
    "Groot huis (5+ kamers)",
    "Gemiddeld huis (3-4 kamers)",
    "Klein huis/appartement (1-2 kamers)",
    "Studentenkamer",
    "Bij ouders/verzorgers"
]

# Location options
LOCATIE_OPTIONS = [
    "Grote stad (Amsterdam, Rotterdam)",
    "Middelgrote stad",
    "Kleinere stad/dorp",
    "Landelijk gebied",
    "Buitenland"
]

# Time commitment options
TIJD_OPTIONS = [
    "Weinig tijd (1-2 uur per week)",
    "Gemiddeld (3-5 uur per week)",
    "Veel tijd (5+ uur per week)",
    "Geen tijd restricties"
]

# Focus areas for action plans
FOCUS_AREAS = [
    "Transport",
    "Voeding",
    "Energie",
    "Afval",
    "Water",
    "Kleding",
    "Vakantie",
    "Inkomen"
]

# Motivation options
MOTIVATIE_OPTIONS = [
    "Geld besparen",
    "Gezondheid verbeteren",
    "Milieu helpen",
    "Sociale druk",
    "Persoonlijke ontwikkeling",
    "Anders"
]

# AI Model settings
DEFAULT_TEMPERATURE = 0.7
MIN_TEMPERATURE = 0.1
MAX_TEMPERATURE = 1.5

# Chat settings
MAX_CHAT_HISTORY = 100
MAX_MESSAGE_LENGTH = 4000

# File upload settings
ALLOWED_EXTENSIONS = ['.pdf', '.txt', '.csv', '.xlsx', '.docx', '.png', '.jpg', '.jpeg']
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

# Database settings
DB_NAME = "ecomind.db"
BACKUP_INTERVAL = 24 * 60 * 60  # 24 hours in seconds

# UI Settings
PAGE_ICON = "🌱"
PRIMARY_COLOR = "#16a34a"
SECONDARY_COLOR = "#059669"