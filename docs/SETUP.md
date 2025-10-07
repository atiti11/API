# Setup Instructions

Follow these steps to set up and run the API project.

## 1. Clone the Repository

```bash
git clone <your-repo-url>
cd <project-root>
```

## 2. Create a Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
```

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## 4. Configure Environment Variables

- Copy `.env.example` to `.env`:
  ```bash
  cp .env.example .env
  ```
- Edit `.env` and set your database credentials, secret keys, and other settings.

## 5. Database Setup

- Review and apply SQL schema in `docs/sql/schema.sql` to your database.
- If using Supabase, follow instructions in `docs/sql/supabase_setup.sql`.

## 6. Run Database Migrations (Piccolo)

```bash
cd app
piccolo migrations forwards all
cd ..
```

## 7. Start the API Server

```bash
cd app
uvicorn main:app --reload
```

## 8. Access the API

- Visit `http://localhost:8000/api/v1/` in your browser or use tools like `curl` or Postman.

## 9. Running Tests

- (If tests are implemented) Run:
  ```bash
  pytest
  ```

---

For troubleshooting, refer to the logs or check the configuration files.
