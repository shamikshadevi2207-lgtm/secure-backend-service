import logging
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from passlib.context import CryptContext

# Load local environment variables. In deployment, configure these as secrets.
load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY", "")
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "")
TOKEN_EXPIRE_MINUTES = int(os.getenv("TOKEN_EXPIRE_MINUTES", "30"))
ALGORITHM = "HS256"

if len(SECRET_KEY) < 32:
    raise RuntimeError("SECRET_KEY must be configured and contain at least 32 characters.")
if not ADMIN_USERNAME or not ADMIN_PASSWORD:
    raise RuntimeError("ADMIN_USERNAME and ADMIN_PASSWORD must be configured.")
if TOKEN_EXPIRE_MINUTES < 1:
    raise RuntimeError("TOKEN_EXPIRE_MINUTES must be at least 1.")

# Store logs locally. The logs directory is excluded from Git.
Path("logs").mkdir(exist_ok=True)
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("logs/app.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger("secure_backend")

password_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
admin_password_hash = password_context.hash(ADMIN_PASSWORD)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")

app = FastAPI(
    title="Secure Backend Service",
    description="A demo API with JWT authentication, logging and safe error handling.",
    version="1.0.0",
)


@app.get("/", tags=["General"])
def home():
    return {"message": "Secure Backend Service is running"}


@app.get("/health", tags=["General"])
def health():
    return {"status": "healthy"}


@app.post("/login", tags=["Authentication"])
def login(form: OAuth2PasswordRequestForm = Depends()):
    valid_user = form.username == ADMIN_USERNAME
    valid_password = password_context.verify(
        form.password, admin_password_hash
    ) if valid_user else False

    if not (valid_user and valid_password):
        logger.warning("Login failed")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    expires_at = datetime.now(timezone.utc) + timedelta(
        minutes=TOKEN_EXPIRE_MINUTES
    )
    access_token = jwt.encode(
        {"sub": ADMIN_USERNAME, "exp": expires_at},
        SECRET_KEY,
        algorithm=ALGORITHM,
    )
    logger.info("Login succeeded for configured admin account")
    return {"access_token": access_token, "token_type": "bearer"}


def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if not username or username != ADMIN_USERNAME:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return username
    except JWTError:
        logger.warning("Rejected invalid or expired access token")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )


@app.get("/protected", tags=["Protected"])
def protected_resource(username: str = Depends(get_current_user)):
    logger.info("Protected resource accessed")
    return {
        "message": "Access granted",
        "user": username,
        "status": "authenticated",
    }


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    logger.warning("Request validation failed for %s", request.url.path)
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": "Request validation failed"},
    )


@app.exception_handler(Exception)
async def unexpected_exception_handler(request, exc):
    logger.exception("Unhandled server error on %s", request.url.path)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"},
    )
