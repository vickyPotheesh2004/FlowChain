import uuid
from dataclasses import dataclass

from fastapi import Depends, Header, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.auth import decode_access_token

from app.domain.enums import Role
from app.domain.models import OrganizationMembership, User


@dataclass(frozen=True)
class Actor:
    user_id: uuid.UUID
    organization_id: uuid.UUID
    role: Role


def get_actor(
    db: Session,
    x_user_id: str | None,
    x_organization_id: str | None,
) -> Actor:
    if not x_user_id or not x_organization_id:
        raise HTTPException(status_code=401, detail={"code": "AUTH_REQUIRED", "message": "Authentication headers required"})
    try:
        user_id, organization_id = uuid.UUID(x_user_id), uuid.UUID(x_organization_id)
    except ValueError as exc:
        raise HTTPException(status_code=401, detail={"code": "INVALID_IDENTITY", "message": "Invalid identity"}) from exc
    membership = db.scalar(select(OrganizationMembership).where(
        OrganizationMembership.user_id == user_id,
        OrganizationMembership.organization_id == organization_id,
        OrganizationMembership.status == "active",
    ))
    if not membership:
        raise HTTPException(status_code=403, detail={"code": "FORBIDDEN", "message": "Organization access denied"})
    return Actor(user_id, organization_id, Role(membership.role))


def require_actor(db: Session = Depends(get_db), x_user_id: str | None = Header(default=None), x_organization_id: str | None = Header(default=None)) -> Actor:
    return get_actor(db, x_user_id, x_organization_id)


def require_authenticated_actor(
    db: Session = Depends(get_db),
    authorization: str | None = Header(default=None),
    x_user_id: str | None = Header(default=None),
    x_organization_id: str | None = Header(default=None),
) -> Actor:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail={"code": "AUTH_REQUIRED", "message": "Bearer authentication required"})
    claims = decode_access_token(authorization[7:])
    token_user_id = claims.get("sub")
    token_org_id = claims.get("org")
    if not token_user_id or not token_org_id:
        raise HTTPException(status_code=401, detail={"code": "INVALID_TOKEN", "message": "Token identity is incomplete"})
    # Ignore caller-supplied identity headers; identity comes only from the verified token.
    return get_actor(db, token_user_id, token_org_id)

