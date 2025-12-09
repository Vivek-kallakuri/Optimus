# Personal Finance Journal

A local-first, AI-powered journaling and budgeting assistant. Talk to it like ChatGPT, and it will help you track expenses, manage budgets, and reflect on your financial and personal habits.

## Features

- 🎙️ **Voice & Text Input**: Speak or type naturally
- 💰 **Smart Expense Tracking**: Automatically extracts expenses, categories, and merchants
- 📊 **Budget Management**: Set budgets, track spending, see what's remaining
- 📝 **Personal Journaling**: Every entry is saved with mood tracking and tags
- 🤖 **LLM-Powered Parsing**: Uses OpenAI to understand natural language (with fallback)
- 🔒 **Local-First**: All data stored in SQLite on your machine
- ⚡ **Fast & Modern**: React + FastAPI for a smooth experience

## Quick Start

### Prerequisites

- Python 3.12+
- Node.js LTS (18+)
- (Optional) OpenAI API key

### Installation & Running

1. **Clone or create the project directory**

2. **Run the start script** (Windows PowerShell):
   ```powershell
   .\scripts\start.ps1
   ```

   This script will:
   - Create a Python virtual environment
   - Install backend dependencies
   - Install frontend dependencies
   - Create a `.env` file if needed
   - Start both servers
   - Open your browser

3. **Add your OpenAI API key** (optional but recommended):
   - Edit the `.env` file in the project root
   - Add your key: `OPENAI_API_KEY=sk-...`
   - Restart the backend server

4. **Start journaling!**
   - Backend: http://127.0.0.1:8000
   - Frontend: http://localhost:5173
   - API Docs: http://127.0.0.1:8000/docs

## Usage Examples

Just type or speak naturally:

- **"I spent $12 at Whataburger for food"**
  - Creates expense, categorizes as "food", merchant "Whataburger"

- **"Set my budget to $2500 this month"**
  - Sets monthly budget

- **"Add $500 to my budget because I got a bonus"**
  - Adds to existing budget with reason

- **"Today was stressful. I overspent on food and skipped the gym"**
  - Logs mood, tracks habits

## Project Structure

```
personal-finance-journal/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app
│   │   ├── config.py            # Settings
│   │   ├── database.py          # SQLite setup
│   │   ├── models.py            # SQLModel definitions
│   │   ├── schemas.py           # Pydantic schemas
│   │   ├── services/            # Business logic
│   │   │   ├── budgeting.py
│   │   │   ├── journaling.py
│   │   │   ├── parsing.py       # LLM integration
│   │   │   └── fallback_parsing.py
│   │   └── routers/             # API endpoints
│   │       ├── budgeting.py
│   │       └── journaling.py
│   ├── requirements.txt
│   └── data/                    # SQLite database (created at runtime)
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── BudgetSummary.jsx
│   │   │   ├── ExpenseList.jsx
│   │   │   ├── JournalPane.jsx
│   │   │   └── VoiceInput.jsx
│   │   ├── api/                 # API client
│   │   └── App.jsx
│   ├── package.json
│   └── vite.config.js
├── scripts/
│   └── start.ps1                # Startup script
├── .env                         # Configuration (create from .env.example)
└── README.md
```

## Technology Stack

**Backend:**
- FastAPI
- SQLModel (SQLAlchemy + Pydantic)
- SQLite with WAL mode
- OpenAI Python SDK

**Frontend:**
- React 18
- Vite
- Tailwind CSS
- Axios
- Web Speech API

## Configuration

Edit `.env` to customize:

```bash
# Required for LLM features (optional for basic functionality)
OPENAI_API_KEY=sk-...

# Optional overrides
OPENAI_MODEL=gpt-4o-mini
DATABASE_URL=sqlite:///./data/journal.db
DEBUG=true
```

## API Endpoints

### Budget
- `POST /api/budget/set` - Set budget
- `POST /api/budget/add` - Add to budget
- `GET /api/budget/summary` - Get budget summary
- `GET /api/budget/expenses` - List expenses

### Journal
- `POST /api/journal/entries` - Create entry (main endpoint)
- `GET /api/journal/entries` - List entries
- `GET /api/journal/entries/{id}` - Get specific entry

### Health
- `GET /api/health` - Health check

## LLM Integration

The system uses OpenAI's API to parse natural language into structured data:

- **With API key**: Uses GPT-4-mini for accurate parsing
- **Without API key**: Falls back to regex-based heuristic parsing
- **Always works**: Basic functionality never depends on LLM

## Future Enhancements

- [ ] Multi-user support
- [ ] Export data (CSV, JSON)
- [ ] Advanced analytics and trends
- [ ] Recurring expenses/income
- [ ] Budget categories with individual limits
- [ ] Mobile app (React Native)
- [ ] Custom habit tracking tables
- [ ] Natural language queries ("How much did I spend on food last week?")
- [ ] Receipt photo parsing
- [ ] Bank account integration

## Development

### Backend only:
```bash
cd backend
python -m venv venv
source venv/Scripts/activate  # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend only:
```bash
cd frontend
npm install
npm run dev
```

### Database migrations:
The app auto-creates tables on startup. For schema changes, consider adding Alembic later.

## License

Personal use project. Modify as you wish!

## Contributing

This is a personal project, but feel free to fork and adapt to your needs!

---

Built with ❤️ for personal finance and self-reflection