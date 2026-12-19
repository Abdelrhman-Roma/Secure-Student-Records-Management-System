
import bcrypt
from dataclasses import dataclass
import os
from .database import execute_query, execute_admin_query


VALID_ROLES = {
    "Admin", "Instructor", "TA", "Student", "Guest"
}


class AuthenticationError(Exception):
    pass


class AuthorizationError(Exception):
    pass


@dataclass(frozen=True)
class Session:
    user_id: int
    username: str
    email: str
    role: str
    clearance: str


# ==========================
# Password Security
# ==========================

def hash_password(password):
    if not isinstance(password, str):
        raise ValueError("Invalid password.")

    if len(password) < 8:
        raise ValueError(
            "Password must contain at least 8 characters."
        )

    encoded = password.encode("utf-8")

    if len(encoded) > 72:
        raise ValueError("Password is too long.")

    return bcrypt.hashpw(
        encoded,
        bcrypt.gensalt(rounds=12)
    ).decode("utf-8")


def verify_password(password, password_hash):
    try:
        return bcrypt.checkpw(
            password.encode("utf-8"),
            password_hash.encode("utf-8")
        )
    except (ValueError, TypeError, AttributeError):
        return False


# ==========================
# Authentication
# ==========================

def authenticate(username, password):
    username = username.strip()

    if not username or not password:
        raise AuthenticationError(
            "Enter your username and password."
        )

    rows = execute_query(
        """
        SELECT UserID, Username, PasswordHash,
               Email, UserRole, ClearanceLevel
        FROM dbo.Users
        WHERE Username = ?
        """,
        (username,),
        fetch=True
    )

    if not rows:
        raise AuthenticationError(
            "Invalid username or password."
        )

    user = rows[0]

    if not verify_password(password, user[2]):
        raise AuthenticationError(
            "Invalid username or password."
        )

    if user[4] not in VALID_ROLES:
        raise AuthenticationError(
            "Invalid account role."
        )

    return Session(
        user_id=user[0],
        username=user[1],
        email=user[3],
        role=user[4],
        clearance=user[5]
    )

# ==========================
# Application Authorization
# ==========================

def require_role(session, *allowed_roles):
    if not isinstance(session, Session):
        raise AuthorizationError(
            "Authentication required."
        )

    rows = execute_query(
        """
        SELECT UserRole
        FROM dbo.Users
        WHERE UserID = ?
        """,
        (session.user_id,),
        fetch=True
    )

    if not rows:
        raise AuthorizationError(
            "Account no longer exists."
        )

    current_role = rows[0][0]

    if current_role != session.role:
        raise AuthorizationError(
            "Your role has changed. Please log in again."
        )

    if current_role not in allowed_roles:
        raise AuthorizationError(
            "Access denied."
        )


# ==========================
# Admin Services
# ==========================
def admin_query(session, query, params=None, fetch=False):
    require_role(session, "Admin")

    password = os.getenv("DB_ADMIN_PASSWORD")

    if not password:
        raise AuthorizationError(
            "Admin database credentials are not configured."
        )

    return execute_admin_query(
        password, query, params, fetch
    )
def get_all_users(session):
    return admin_query(
        session,
        """
        SELECT UserID, Username, Email, UserRole
        FROM dbo.vw_AdminUsers
        ORDER BY UserID
        """,
        fetch=True
    )


def get_role_requests(session):
    return admin_query(
        session,
        """
        SELECT RequestID, Username, UserRole,
               RequestedRole, Status, RequestDate,
               Reason, Comments
        FROM dbo.vw_AdminRoleRequests
        ORDER BY RequestID DESC
        """,
        fetch=True
    )


def review_role_request(session, request_id, decision):
    if decision not in ("Approved", "Rejected"):
        raise ValueError("Invalid decision.")

    return admin_query(
        session,
        "EXEC dbo.ReviewRoleRequest ?, ?, ?",
        (request_id, session.user_id, decision)
    )


def assign_user_role(session, user_id, new_role):
    require_role(session, "Admin")

    if new_role not in ("Student", "TA", "Instructor"):
        raise ValueError("Invalid role.")

    if user_id == session.user_id:
        raise AuthorizationError(
            "You cannot change your own role."
        )

    return admin_query(
        session,
        "EXEC dbo.AssignUserRole ?, ?, ?",
        (session.user_id, user_id, new_role)
    )

CLEARANCE_LEVELS = {
    "Public": 0,
    "Confidential": 1,
    "Secret": 2,
    "Top Secret": 3
}


def require_clearance(session, required_level):
    require_role(session, *VALID_ROLES)

    rows = execute_query(
        """
        SELECT ClearanceLevel
        FROM dbo.Users
        WHERE UserID = ?
        """,
        (session.user_id,),
        fetch=True
    )

    if not rows:
        raise AuthorizationError("Account not found.")

    current_level = rows[0][0]

    if (
        current_level not in CLEARANCE_LEVELS
        or required_level not in CLEARANCE_LEVELS
    ):
        raise AuthorizationError("Invalid clearance level.")

    if current_level != session.clearance:
        raise AuthorizationError(
            "Clearance changed. Please log in again."
        )

    if CLEARANCE_LEVELS[current_level] < CLEARANCE_LEVELS[required_level]:
        raise AuthorizationError(
            "Access denied: insufficient security clearance."
        )
