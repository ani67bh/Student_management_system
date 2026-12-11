# Student Management System

## Project Structure
```
an9m/
├── student_fapi/        # FastAPI backend
│   ├── main.py          # API routes + Pydantic models + JWT auth
│   ├── students.json    # Data store (flat JSON, no database)
│   └── users.json       # User accounts (flat JSON)
├── student_streamlit/   # Streamlit frontend
│   └── app.py           # Login screen + all tabs
├── student_agent.py     # CLI conversational agent (Claude + tool use)
├── student_mgmt_test_report.html   # Web-based API test report
├── student_mgmt_pytest_report.html # Web-based pytest report
├── .env                 # API keys (ANTHROPIC_API_KEY, GEMINI_API_KEY)
└── .venv/               # Python virtual environment
```

## Run Commands
Always use the `.venv` binaries — uvicorn and streamlit are NOT on system PATH.

```bash
# Backend (port 8000)
cd student_fapi && /Users/rishithbhowmick/Desktop/an9m/.venv/bin/uvicorn main:app --reload

# Frontend (port 8501)
cd student_streamlit && /Users/rishithbhowmick/Desktop/an9m/.venv/bin/streamlit run app.py

# CLI Agent
cd /Users/rishithbhowmick/Desktop/an9m && /Users/rishithbhowmick/Desktop/an9m/.venv/bin/python student_agent.py
```

## Authentication
JWT-based auth added to all student endpoints.

| Username | Password    | Role  | Access                        |
|----------|-------------|-------|-------------------------------|
| admin    | admin123    | admin | Full access + delete all      |
| teacher  | teacher123  | user  | Read + Add + Update + Delete  |

- `POST /auth/login` — returns JWT token (expires in 8 hours)
- `POST /auth/register` — admin only, creates new users
- All `/students` endpoints require `Authorization: Bearer <token>`
- `DELETE /students` (delete all) requires admin role

## Student Fields
| Field   | Type    | Constraints                        |
|---------|---------|------------------------------------|
| id      | int     | > 0, unique, manually provided     |
| name    | str     | min length 1, no blank strings     |
| age     | int     | > 17                               |
| email   | str     | valid email format, unique         |
| contact | str     | 7–15 characters                    |
| course  | str     | min length 1, no blank strings     |
| city    | str     | min length 1, no blank strings     |
| gender  | Literal | "Male" / "Female" / "Other" only   |

## API Endpoints
- `POST   /auth/login`              — login, returns JWT
- `POST   /auth/register`           — create user (admin only)
- `GET    /students`                — list (filters: course, min_age, max_age, skip, limit)
- `GET    /students/{id}`           — single student
- `GET    /students/search?name=`   — partial name match
- `GET    /students/stats`          — total, avg age, per course/gender/city
- `POST   /students`                — create (201)
- `PUT    /students/{id}`           — update
- `DELETE /students/{id}`           — delete one
- `DELETE /students`                — delete all (admin only)

## Frontend Tabs
Browse · Search · Stats · Add · Update · Delete
(Login screen shown first — token stored in session state)

## CLI Agent (student_agent.py)
- Powered by Claude (`claude-sonnet-4-6`) via Anthropic SDK
- Tools: get_all_students, get_student, search_students, update_student_email
- Reads ANTHROPIC_API_KEY from `.env` file or prompts at startup
- Prompt caching on system prompt

## RAG Agent (student_rag2.py)
- Powered by LangChain + Claude (`claude-sonnet-4-6`)
- Retrieval: BM25 keyword search (`rank_bm25`) — no ML model, works on Python 3.15
- Reads directly from `students.json` — no backend server needed
- Requires only `ANTHROPIC_API_KEY`
- Run: `.venv/bin/python student_rag2.py`

## Rules
- Do not switch to a database unless explicitly asked — storage is `students.json` / `users.json`
- Gender must always be a dropdown: Male / Female / Other
- Email uniqueness is enforced at the API level
- Blank name, course, city, contact are rejected with 400
- Password hashing uses sha256_crypt (passlib) — bcrypt not available on Python 3.15
- JWT secret key is in `main.py` — change before production deployment
