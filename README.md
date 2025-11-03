# API Project

This project is a modular Python API designed for managing customers, communications, analytics, and more. The codebase is organized for scalability and maintainability, using best practices for structure and separation of concerns.

## Project Structure

```
app/
├── core/           # Core configuration, security, and dependencies
├── db/             # Database models, CRUD operations, and migrations
├── routers/        # API route definitions (v1)
├── schemas/        # Pydantic schemas for request/response validation
├── services/       # Business logic and integrations
├── utils/          # Utility functions (logging, email, etc.)
├── main.py         # Application entry point
├── __init__.py
```

## Setup & Deployment

### Prerequisites

- Python 3.11+
- [pip](https://pip.pypa.io/en/stable/)
- (Optional) [virtualenv](https://virtualenv.pypa.io/en/latest/) for isolated environments
- Database (configured in `app/core/config.py`)

### Installation

1. **Clone the repository:**

   ```bash
   git clone <your-repo-url>
   cd <project-root>
   ```

2. **Create and activate a virtual environment (recommended):**

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**

   - Copy `.env.example` to `.env` and update values as needed.

5. **Run database migrations (if using Piccolo):**
   ```bash
   cd app
   piccolo migrations forwards all
   cd ..
   ```

### Running the API

```bash
cd app
uvicorn main:app --reload
```

- The API will be available at `http://localhost:8000`.

### Deployment

For production deployments, consider using:

- **Gunicorn** with Uvicorn workers:
  ```bash
  gunicorn main:app -k uvicorn.workers.UvicornWorker
  ```
- **Docker**: Create a `Dockerfile` and use container orchestration as needed.
- **Environment Variables**: Ensure `.env` is configured securely for production.

### Documentation

- API documentation can be found in `docs/API.md`.
- Setup instructions and SQL schema are in `docs/SETUP.md` and `docs/sql/`.

## Contributing

1. Fork the repository.
2. Create your feature branch (`git checkout -b feature/fooBar`).
3. Commit your changes.
4. Push to the branch.
5. Open a pull request.

---

**For more details, see the documentation in the `docs/` folder.**

## Fly.io deployment

Set up fly.toml.
