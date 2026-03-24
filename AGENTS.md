# AGENTS.md - Low Volatility Dividend Strategy

## 1. Build & Test Commands

### Python Backend
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8000

# Run tests
pytest tests/unit/test_strategy_logic.py -v
pytest tests/unit/test_strategy_logic.py::test_macd_signal_detection -v
pytest --cov=core --cov-report=html

# Lint
ruff check .
ruff check --fix .
```

### Node.js API
```bash
cd api
npm install && npm run dev
npm test
npm test -- tests/routes/stocks.test.ts
npm run lint && npm run typecheck
```

### React Frontend
```bash
cd web
npm install && npm run dev
npm test -- --testPathPattern=Signals.test.tsx
npm run lint
```

---

## 2. Code Style Guidelines

### Python (Backend)
- **Imports**: stdlib → third-party → local; use absolute imports; max 100 chars/line
- **Formatting**: Black, Ruff; 4 spaces; no tabs
- **Types**: Type hints for all signatures; Pydantic for config
- **Naming**: snake_case (vars/funcs), PascalCase (classes), UPPER_CASE (constants)
- **Private**: `_leading_underscore`
- **Error Handling**: Use `core/errors.py` ErrorCode enum:
  ```python
  from core.errors import ErrorCode
  raise AppException(*ErrorCode.BIZ_STOCK_NOT_FOUND)
  ```
- **Logging**: DEBUG/INFO/WARN/ERROR with request_id
- **Docstrings**: Google-style

### TypeScript (API & Frontend)
- **Imports**: Absolute with `@/` prefix; named exports preferred
- **Formatting**: Prettier; ESLint; 2 spaces
- **Types**: strict mode; interfaces over types; readonly; avoid `any`
- **Naming**: camelCase (vars/funcs), PascalCase (classes/interfaces/types), kebab-case.ts files
- **Error Handling**: Custom ApiError class with code/status/message

---

## 3. Project Structure
```
low-volatility-dividend/
├── backend/           # Python core (FastAPI)
│   ├── config/       # Settings, YAML configs
│   ├── core/         # Engine, indicators, risk
│   ├── models/       # SQLAlchemy schemas
│   ├── services/     # Business logic
│   ├── tests/        # pytest
│   └── main.py
├── api/              # Node.js REST API
│   └── src/          # routes, controllers, middleware
├── web/              # React + TypeScript
│   └── src/          # components, pages, hooks, store
└── data/             # SQLite (gitignored)
```

---

## 4. Database Conventions
- Tables: `snake_case`, plural (`stocks`, `signals`)
- Indexes: `idx_{table}_{column}`
- Foreign keys: `fk_{table}_{referenced_table}`

---

## 5. Testing Guidelines
- **Unit**: One assertion per test; descriptive names; mock external deps; <100ms
- **Integration**: Test component interactions; use test db; cleanup after
- **Fixtures**: `tests/fixtures/`

---

## 6. Error Codes (Python)
```python
# backend/core/errors.py
class ErrorCode:
    SYS_INTERNAL_ERROR = ("SYS001", 500, "Internal server error")
    PARAM_INVALID = ("PARAM001", 400, "Invalid parameters")
    BIZ_STOCK_NOT_FOUND = ("BIZ001", 404, "Stock not found")
```

---

## 7. Key Dependencies

| Layer | Tools |
|-------|-------|
| Python | pytest, pydantic, sqlalchemy, pandas |
| Node | express, zod, vitest |
| Frontend | react, zustand, @tanstack/react-query, recharts |

---

## 8. Git Conventions
- Branches: `feature/`, `fix/`, `docs/` prefixes
- Commits: conventional format (`feat:`, `fix:`, `test:`)
- Always run linters/tests before committing