# T5 - Secure Backend Service

## Project overview
A beginner-friendly FastAPI backend demonstrating authentication, request validation, application logging, safe error handling, and environment-based configuration.

## Features
- JWT bearer-token authentication
- Password hashing with bcrypt
- Protected API endpoint
- Environment variables for credentials and token settings
- Console and file logging
- Safe HTTP error responses
- Interactive Swagger documentation
- Health-check endpoint

## Technology stack
- Python
- FastAPI
- Uvicorn
- JWT (python-jose)
- Passlib and bcrypt
- python-dotenv

## Setup in GitHub Codespaces

1. Open this repository in GitHub Codespaces.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Copy `.env.example` to a file named `.env`.
4. Replace the placeholder values in `.env`. Generate a strong key with:

   ```bash
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

5. Start the API:

   ```bash
   uvicorn app:app --reload --host 0.0.0.0 --port 8000
   ```

6. Open the forwarded port 8000 and visit `/docs`.

## Test the API

- `GET /` - service welcome message
- `GET /health` - health status
- `POST /login` - submit the configured admin username and password as form data to receive a JWT
- `GET /protected` - requires a valid Bearer token

In Swagger UI, execute `POST /login`, copy the returned access token, click **Authorize**, enter the token, and then execute `GET /protected`.

## Security notes
- Never commit `.env`; it is excluded by `.gitignore`.
- Keep real credentials in local environment variables or Codespaces/ deployment secrets.
- This is an educational demo with one environment-configured admin account, not a complete multi-user production identity system.
- For production, add persistent user storage, login rate limiting, HTTPS, secret rotation, monitoring, and automated tests.

## Main output
**Secure Backend Service**
