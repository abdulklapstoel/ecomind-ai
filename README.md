# 🌿 EcoMind AI — Jouw duurzaamheids AI Coach

> **Transform your lifestyle sustainably** with personalized advice, action plans, and impact tracking powered by Groq's Llama 3.3 70B model.

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://ecomind.streamlit.app)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-green)
![License: MIT](https://img.shields.io/badge/License-MIT-blue)

---

## ✨ Features

### 💬 **AI Chat** (`1_Chat.py`)
- **24-message conversation memory** with context-aware responses
- **5 distinct modes**:
  - **Standard** — Balanced, friendly advice (temp: 0.82)
  - **Creative** — Unconventional sustainability ideas (temp: 1.45)
  - **Roast** — Gordon Ramsay style, honest feedback (temp: 1.65)
  - **Analytic** — Fact-based, data-driven analysis (temp: 0.40)
  - **Custom** — Control temperature for your style
- Real-time streaming responses
- Smart temperature tuning for optimal outputs

### 📋 **Personalized Action Plans** (`2_Actieplan.py`)
- **8-field profile form** (age, transport, diet, location, etc.)
- **AI-generated daily/weekly routines** with specific:
  - App names & website links
  - Exact times & durations
  - Product names & budgets
  - 30-day challenges & milestones
- Adjustable creativity slider (0.7–2.0 temperature)
- Saves to session history

### 📊 **Impact Analysis** (`3_Impact.py`)
- **4-category eco scoring** (Transport, Diet, Energy, Waste)
- **Interactive Plotly visualizations**:
  - Gauge chart for overall score
  - Bar chart for category breakdown
- **AI impact explanation** with:
  - Real CO₂ numbers & cost savings
  - Top improvement areas
  - First-step action items
  - Surprising sustainability facts
- Score ranges 1-10 (10 = most sustainable)

### 📈 **Dashboard** (`4_Dashboard.py`)
- **Timeline tracking** of all analyses & action plans
- **Metrics cards** showing progress
- **Multi-tab interface**:
  - Impact history with trend visualization
  - Action plans archive
  - Sustainability tips
- Stores full session data for review

### ℹ️ **About** (`5_Over.py`)
- Project roadmap & open-source roadmap
- Tech stack documentation
- Installation & deployment guides
- GitHub links

### 📥 **Export & Download** (`6_Exports.py`) — NEW
- **PDF generation** for action plans & impact reports
- Professional formatting with charts
- Ready-to-print & shareable formats

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| **Frontend** | [Streamlit](https://streamlit.io) 1.32+ |
| **AI/LLM** | [Groq API](https://groq.com) + Llama 3.3 70B |
| **Visualization** | Plotly 5.20+, Custom CSS |
| **Styling** | 700+ lines custom CSS (dark theme, responsive) |
| **PDF Export** | ReportLab 4.0+ |
| **Logging** | Python `logging` module |
| **Config** | Python `dotenv` |
| **Language** | Dutch (🇧🇪/🇳🇱) |

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Groq API key (free at [console.groq.com](https://console.groq.com/keys))

### Installation

```bash
# Clone repo
git clone https://github.com/yourusername/eco-ai.git
cd eco-ai

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
echo "GROQ_API_KEY=gsk_your_key_here" > .env

# Run app
streamlit run app.py
```

The app will open at `http://localhost:8501`

---

## 📁 Project Structure

```
eco-ai/
├── app.py                          # Home page (entrypoint)
├── requirements.txt                # Dependencies
├── Config.toml                     # Streamlit config
│
├── pages/
│   ├── 1_Chat.py                  # AI conversation page
│   ├── 2_Actieplan.py             # Personal action plans
│   ├── 3_Impact.py                # Eco score analysis
│   ├── 4_Dashboard.py             # Tracking & history
│   ├── 5_Over.py                  # About & roadmap
│   └── 6_Exports.py               # PDF downloads (NEW)
│
├── utils/
│   ├── ai.py                      # Groq API integration
│   ├── navbar.py                  # Sidebar navigation
│   ├── styles.py                  # Custom CSS in Python
│   ├── constants.py               # Global constants & options (NEW)
│   ├── scoring.py                 # Eco score calculation (NEW)
│   ├── validation.py              # Input validation (NEW)
│   ├── logger.py                  # Logging configuration (NEW)
│   ├── pdf_export.py              # PDF generation (NEW)
│   └── __init__.py
│
├── logs/                          # Log files (auto-created)
│   ├── ecomind_YYYYMMDD.log
│   └── ecomind_errors_YYYYMMDD.log
│
└── README.md                      # This file
```

---

## 🎯 Usage Examples

### Chat Mode
```
User: "Hoe bespaar ik 1 ton CO2 per jaar?"
EcoMind (Standard): "Hier zijn 3 concrete manieren..."
EcoMind (Roast): "1 ton? Hold up, je rijdt waarschijnlijk Auto (alleen)..."
```

### Action Plan
1. Fill out profile (age, diet, location, budget, etc.)
2. Select focus areas (Transport, Voeding, Energie, etc.)
3. AI generates **personalized daily/weekly routine** with:
   - Specific times (06:30 breakfast, 17:00 carpool, etc.)
   - App names (GoFetch, Too Good To Go, etc.)
   - Exact CO₂ savings
   - 30-day challenge

### Impact Analysis
1. Select lifestyle choices (4 categories)
2. Get eco score 1-10 with:
   - Interactive gauge + bar charts
   - AI explanation with CO₂ numbers
   - Top 3 improvement areas
   - First action to take today
3. **Save to dashboard** for progress tracking

---

## 🔑 Configuration

### Environment Variables
Create `.env` file:
```env
GROQ_API_KEY=gsk_your_key_here
```

### Streamlit Settings
Edit `.streamlit/config.toml`:
```toml
[client]
showErrorDetails = false

[theme]
primaryColor = "#16a34a"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f2f6"
textColor = "#052e16"
font = "sans serif"
```

### Constants
Edit `utils/constants.py` to customize:
- Transport/diet/energy options
- Score weights & color scheme
- AI temperature settings
- Form limits & constraints

---

## 🔐 Security & Privacy

✅ **What we do:**
- All data stays in **your browser session** (no database)
- API key stored locally in `.env` (git-ignored)
- No tracking or analytics

⚠️ **What you should do:**
- Never commit `.env` to git (check `.gitignore`)
- Use Streamlit Secrets for production: [docs.streamlit.io/deploy/streamlit-cloud/deploy-your-app/secrets-management](https://docs.streamlit.io/deploy/streamlit-cloud/deploy-your-app/secrets-management)
- Rotate API keys regularly

---

## 📊 AI Prompts & Modes

### System Prompts
Each mode uses a specialized system prompt optimized for the task:

| Mode | Temp | Tone | Use Case |
|------|------|------|----------|
| **chat** | 0.82 | Warm, witty | General Q&A |
| **analyse** | 0.40 | Factual | Impact scoring |
| **actieplan** | 1.05 | Creative-specific | Action plans |
| **creatief** | 1.45 | Unconventional | New ideas |
| **roast** | 1.65 | Spicy-honest | Playful feedback |

Prompts are in `utils/ai.py` — edit to customize tone/style.

---

## 🐛 Logging & Debugging

Logs are auto-created in `logs/`:
```
logs/
├── ecomind_20260327.log           # Daily logs
└── ecomind_errors_20260327.log    # Errors only
```

To enable debug logging:
```python
from utils.logger import setup_logging
logger = setup_logging(__name__, level=logging.DEBUG)
```

---

## 📈 Future Roadmap

### Phase 2: Database & Persistence
- [ ] SQLite database for saving user data
- [ ] User accounts (optional)
- [ ] Long-term progress tracking
- [ ] Data export (CSV, JSON)

### Phase 3: Advanced Features
- [ ] Multi-language support (EN, FR, DE)
- [ ] Mobile app (React Native)
- [ ] Gamification (badges, leaderboards)
- [ ] Email reminders & notifications
- [ ] Social sharing (Instagram, Twitter)
- [ ] Integration with health apps (Apple Health, Google Fit)

### Phase 4: Analytics & Insights
- [ ] Aggregate impact tracking
- [ ] CO₂ savings calculator
- [ ] Comparison with peers
- [ ] Public eco leaderboards

---

## 🤝 Contributing

We welcome contributions! To improve EcoMind:

1. **Fork** the repo
2. **Create a feature branch**: `git checkout -b feature/your-feature`
3. **Make changes** & test locally: `streamlit run app.py`
4. **Commit**: `git commit -m "Add feature X"`
5. **Push**: `git push origin feature/your-feature`
6. **Open PR** with description

### Code Style
- Python 3.11+ syntax
- Type hints on all functions
- Comprehensive docstrings
- Dutch UI text, English comments

---

## 📝 License

MIT License — See [LICENSE](LICENSE) for details.

---

## 💬 Support & Community

- **Questions?** Open an [Issue](https://github.com/yourusername/eco-ai/issues)
- **Ideas?** Submit a [Discussion](https://github.com/yourusername/eco-ai/discussions)
- **Report bug** [Bug Report Template](https://github.com/yourusername/eco-ai/issues/new?template=bug_report.md)

---

## 👏 Credits

- **Groq** for fast LLM inference
- **Streamlit** for the framework
- **Llama 3.3 70B** for natural language capabilities
- **EcoMind Community** for feedback & ideas

---

## 📞 Contact

- **Email**: info@ecomind.io
- **Twitter**: [@ecomind_ai](https://twitter.com/ecomind_ai)
- **Website**: https://ecomind.io
- **GitHub**: [yourusername/eco-ai](https://github.com/yourusername/eco-ai)

---

**Made with 💚 for a sustainable future**
