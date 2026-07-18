from datetime import datetime

from extensions import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(db.String(100), nullable=False)

    email = db.Column(db.String(150), unique=True, nullable=False)

    password = db.Column(db.String(255), nullable=False)

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )


class Client(db.Model):
    __tablename__ = "clients"

    id = db.Column(db.Integer, primary_key=True)

    client_name = db.Column(db.String(150), nullable=False)

    client_id = db.Column(db.String(100), unique=True, nullable=False)

    client_secret = db.Column(db.String(255), nullable=False)

    redirect_uri = db.Column(db.String(255), nullable=False)

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )



class AuthorizationCode(db.Model):
    __tablename__ = "authorization_codes"

    id = db.Column(db.Integer, primary_key=True)

    code = db.Column(db.String(255), unique=True, nullable=False)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    client_id = db.Column(
        db.Integer,
        db.ForeignKey("clients.id"),
        nullable=False
    )

    expires_at = db.Column(db.DateTime, nullable=False)

    used = db.Column(
        db.Boolean,
        default=False
    )


class RefreshToken(db.Model):
    __tablename__ = "refresh_tokens"

    id = db.Column(db.Integer, primary_key=True)

    refresh_token = db.Column(
        db.String(255),
        unique=True,
        nullable=False
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    client_id = db.Column(
        db.Integer,
        db.ForeignKey("clients.id"),
        nullable=False
    )

    expires_at = db.Column(db.DateTime, nullable=False)

    revoked = db.Column(
        db.Boolean,
        default=False
    )