from flask import Blueprint,render_template,request,redirect,url_for,session,current_app
from extensions import db, bcrypt
from models import User,Client,AuthorizationCode,RefreshToken
import jwt
from datetime import datetime, timedelta
import secrets
from urllib.parse import urlencode
from flask import jsonify
from jwt import ExpiredSignatureError, InvalidTokenError
from itsdangerous import URLSafeTimedSerializer
from itsdangerous import SignatureExpired, BadSignature
import re
import requests

auth = Blueprint("auth", __name__)


@auth.route("/register", methods=["GET"])
def register_page():

    return render_template("register.html")


@auth.route("/register", methods=["POST"])
def register_user():

    username = request.form.get("username")
    email = request.form.get("email")
    password = request.form.get("password")
    
    email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"

    if not re.match(email_pattern, email):
        return "Please enter a valid email address."
    
    
    existing_username = User.query.filter_by(
    username=username
    ).first()

    if existing_username:
        return "Username already exists."

    existing_user = User.query.filter_by(email=email).first()

    if existing_user:
        return "Email already registered."

    hashed_password = bcrypt.generate_password_hash(password).decode("utf-8")

    new_user = User(
        username=username,
        email=email,
        password=hashed_password
    )

    db.session.add(new_user)
    db.session.commit()

    return redirect(url_for("auth.login_page"))


@auth.route("/login", methods=["GET"])
def login_page():

    return render_template("login.html")


@auth.route("/login", methods=["POST"])
def login_user():

    email = request.form.get("email")
    password = request.form.get("password")
    remember_me = request.form.get("remember_me")

    user = User.query.filter_by(email=email).first()

    if not user:

        return "User not found."

    password_match = bcrypt.check_password_hash(
        user.password,
        password
    )

    if not password_match:

        return "Incorrect password."

  
    if remember_me:

        session.permanent = True

        current_app.permanent_session_lifetime = timedelta(days=30)

    else:

        session.permanent = False

    session["user_id"] = user.id
    session["username"] = user.username

    return redirect(url_for("auth.profile"))


@auth.route("/profile")
def profile():

    if "user_id" not in session:
        return redirect(url_for("auth.login_page"))

    return render_template("profile.html")


    
@auth.route("/client/register", methods=["GET"])
def client_register_page():

    if "user_id" not in session:
        return redirect(url_for("auth.login_page"))

    return render_template("client_register.html")



@auth.route("/client/register", methods=["POST"])
def register_client():

    if "user_id" not in session:
        return redirect(url_for("auth.login_page"))

    client_name = request.form.get("client_name")

    redirect_uri = "http://127.0.0.1:5000/test_callback"


    client_id = secrets.token_urlsafe(32)

    client_secret = secrets.token_urlsafe(48)
    
    hashed_client_secret = bcrypt.generate_password_hash(
    client_secret
    ).decode("utf-8")

    new_client = Client(

    client_name=client_name,

    client_id=client_id,

    client_secret=hashed_client_secret,

    redirect_uri=redirect_uri

)

    db.session.add(new_client)
    db.session.commit()
    
    session["client_id"] = client_id
    session["client_secret"] = client_secret
    session["redirect_uri"] = redirect_uri

    return render_template(
    "client_success.html",
    client_name=client_name,
    client_id=client_id,
    client_secret=client_secret,
    redirect_uri=redirect_uri
)
    



@auth.route("/authorize", methods=["GET", "POST"])
def authorize():

    if "user_id" not in session:
        print("User is NOT logged in.")
        return redirect(url_for("auth.login_page"))

    client_id = request.args.get("client_id")
    redirect_uri = request.args.get("redirect_uri")

    print("Client ID from URL :", repr(client_id))
    print("Redirect URI       :", repr(redirect_uri))

    client = Client.query.filter_by(client_id=client_id).first()

    if client is None:
        print("Invalid Client ID")
        return "Invalid Client ID"


    if client.redirect_uri != redirect_uri:
        print("Redirect URI Mismatch")
        return "Redirect URI does not match"


    if request.method == "GET":
        print("Showing Authorization Page")

        return render_template(
            "authorize.html",
            client=client
        )

    print("User approved the request.")


    code = secrets.token_urlsafe(32)

    expires = datetime.utcnow() + timedelta(minutes=10)

    authorization_code = AuthorizationCode(
        code=code,
        user_id=session["user_id"],
        client_id=client.id,
        expires_at=expires
    )

    db.session.add(authorization_code)
    db.session.commit()

    print("Authorization Code Generated :", code)
    

    parameters = urlencode({
        "code": code
    })

    redirect_url = f"{redirect_uri}?{parameters}"

    return redirect(redirect_url)




@auth.route("/token", methods=["POST"])
def token():

    client_id = request.form.get("client_id")

    client_secret = request.form.get("client_secret")

    code = request.form.get("code")

    client = Client.query.filter_by(
        client_id=client_id
    ).first()

    if client is None:

        return jsonify({

            "error": "Invalid Client ID"

        })

    password_match = bcrypt.check_password_hash(

    client.client_secret,

    client_secret
)

    if not password_match:
        return jsonify({

        "error": "Invalid Client Secret"

    })


    authorization_code = AuthorizationCode.query.filter_by(
        code=code
    ).first()

    if authorization_code is None:

        return jsonify({

            "error": "Invalid Authorization Code"

        })

    if authorization_code.used:

        return jsonify({

            "error": "Authorization Code Already Used"

        })

    if authorization_code.expires_at < datetime.utcnow():

        return jsonify({

            "error": "Authorization Code Expired"

        })

    authorization_code.used = True

    db.session.commit()

    user = User.query.get(
        authorization_code.user_id
    )


    payload = {

        "user_id": user.id,

        "client_id": client.client_id,

        "email": user.email,

        "iat": datetime.utcnow(),

        "exp": datetime.utcnow() + timedelta(minutes=15)

    }


    access_token = jwt.encode(

        payload,

        current_app.config["JWT_SECRET_KEY"],

        algorithm="HS256"

    )
    
    refresh_token_value = secrets.token_urlsafe(64)

    refresh_token = RefreshToken(

    refresh_token=refresh_token_value,

    user_id=user.id,

    client_id=client.id,

    expires_at=datetime.utcnow() + timedelta(days=30)

)

    db.session.add(refresh_token)

    db.session.commit()


    return jsonify({

        "access_token": access_token,

        "refresh_token": refresh_token_value,

        "token_type": "Bearer",

        "expires_in": 900

    })
    
    
@auth.route("/api/profile", methods=["GET"])
def api_profile():

    auth_header = request.headers.get("Authorization")

    if auth_header is None:

        return jsonify({

            "error": "Authorization Header Missing"

        })


    if not auth_header.startswith("Bearer "):

        return jsonify({

            "error": "Invalid Authorization Header"

        })

    access_token = auth_header.split(" ")[1]

    try:

        payload = jwt.decode(

            access_token,

            current_app.config["JWT_SECRET_KEY"],

            algorithms=["HS256"]

        )

    except ExpiredSignatureError:

        return jsonify({

            "error": "Access Token Expired"

        })

    except InvalidTokenError:

        return jsonify({

            "error": "Invalid Access Token"

        })

    user = User.query.get(
        payload["user_id"]
    )

    if user is None:

        return jsonify({

            "error": "User Not Found"

        })

    return jsonify({

        "id": user.id,

        "username": user.username,

        "email": user.email

    })
    
    

@auth.route("/refresh", methods=["POST"])
def refresh():

    refresh_token_value = request.form.get("refresh_token")

    refresh_token = RefreshToken.query.filter_by(
        refresh_token=refresh_token_value
    ).first()

    if refresh_token is None:

        return jsonify({

            "error": "Invalid Refresh Token"

        })

    if refresh_token.revoked:

        return jsonify({

            "error": "Refresh Token Revoked"

        })

    if refresh_token.expires_at < datetime.utcnow():

        return jsonify({

            "error": "Refresh Token Expired"

        })

    user = User.query.get(
        refresh_token.user_id
    )

    client = Client.query.get(
        refresh_token.client_id
    )

    payload = {

        "user_id": user.id,

        "client_id": client.client_id,

        "email": user.email,

        "iat": datetime.utcnow(),

        "exp": datetime.utcnow() + timedelta(minutes=15)

    }

    new_access_token = jwt.encode(

        payload,

        current_app.config["JWT_SECRET_KEY"],

        algorithm="HS256"

    )

    return jsonify({

        "access_token": new_access_token,

        "token_type": "Bearer",

        "expires_in": 900

    })
    
    

@auth.route("/logout")
def logout():

    if "user_id" not in session:

        return redirect(url_for("auth.login_page"))

    user_id = session["user_id"]

    refresh_tokens = RefreshToken.query.filter_by(
        user_id=user_id
    ).all()

    for token in refresh_tokens:

        token.revoked = True

    db.session.commit()


    session.clear()

    return """

    <h2>Logout Successful</h2>

    <br>

    All refresh tokens have been revoked.

    <br><br>

    <a href="/login">Login Again</a>

    """
    

@auth.route("/users", methods=["GET"])
def get_users():

    users = User.query.all()

    user_list = []

    for user in users:

        user_data = {

            "id": user.id,

            "username": user.username,

            "email": user.email

        }

        user_list.append(user_data)

    return jsonify(user_list)



@auth.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):

    user = User.query.get(user_id)

    if user is None:

        return jsonify({

            "error": "User Not Found"

        })

    return jsonify({

        "id": user.id,

        "username": user.username,

        "email": user.email

    })
    
    

@auth.route("/users/<int:user_id>", methods=["PUT"])
def update_user(user_id):

    user = User.query.get(user_id)

    if user is None:

        return jsonify({

            "error": "User Not Found"

        })

    data = request.get_json()

    if "username" in data:

        user.username = data["username"]

    if "email" in data:

        user.email = data["email"]

    db.session.commit()

    return jsonify({

        "message": "User Updated Successfully",

        "id": user.id,

        "username": user.username,

        "email": user.email

    })
    
    
    
@auth.route("/users/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):

    user = User.query.get(user_id)

    if user is None:

        return jsonify({

            "error": "User Not Found"

        })

    db.session.delete(user)
    db.session.commit()

    return jsonify({

        "message": "User Deleted Successfully"

    })
    
    
@auth.route("/forgot-password", methods=["GET"])
def forgot_password_page():

    return render_template("forgot_password.html")


@auth.route("/forgot-password", methods=["POST"])
def forgot_password():

    email = request.form.get("email")

    user = User.query.filter_by(email=email).first()

    if not user:
        return "Email not found."

    serializer = URLSafeTimedSerializer(
        current_app.config["SECRET_KEY"]
    )

    token = serializer.dumps(email)

    reset_link = url_for(
        "auth.reset_password_page",
        token=token,
        _external=True
    )

    return f"""
    <h3>Password Reset Link</h3>

    <a href="{reset_link}">
        {reset_link}
    </a>
    """
    
    
@auth.route("/reset-password/<token>", methods=["GET"])
def reset_password_page(token):

    return render_template(
        "reset_password.html",
        token=token
    )
    
    
@auth.route("/reset-password", methods=["POST"])
def reset_password():

    token = request.form.get("token")

    new_password = request.form.get("new_password")

    serializer = URLSafeTimedSerializer(
        current_app.config["SECRET_KEY"]
    )

    try:

        email = serializer.loads(
            token,
            max_age=600
        )

    except SignatureExpired:

        return "Reset link has expired."

    except BadSignature:

        return "Invalid reset link."

    user = User.query.filter_by(
        email=email
    ).first()

    if not user:

        return "User not found."

    hashed_password = bcrypt.generate_password_hash(
        new_password
    ).decode("utf-8")

    user.password = hashed_password

    db.session.commit()

    return """
    <h2>Password Reset Successfully</h2>

    <a href="/login">
        Login Again
    </a>
    """
    
@auth.route("/change-password", methods=["GET"])
def change_password_page():

    if "user_id" not in session:
        return redirect(url_for("auth.login_page"))

    return render_template("change_password.html")


@auth.route("/change-password", methods=["POST"])
def change_password():

    if "user_id" not in session:
        return redirect(url_for("auth.login_page"))

    current_password = request.form.get("current_password")
    new_password = request.form.get("new_password")
    confirm_password = request.form.get("confirm_password")

    user = User.query.get(session["user_id"])

    if not bcrypt.check_password_hash(user.password, current_password):
        return "Current password is incorrect."

    if new_password != confirm_password:
        return "New password and Confirm password do not match."

    hashed_password = bcrypt.generate_password_hash(
        new_password
    ).decode("utf-8")

    user.password = hashed_password

    db.session.commit()

    return """
    <h2>Password Changed Successfully!</h2>

    <a href="/profile">Go Back to Profile</a>
    """
    
@auth.route("/client")
def oauth_client():

    return render_template("oauth_client.html")


@auth.route("/client/login")
def client_login():

    client = Client.query.first()

    if client is None:

        return "No OAuth Client Registered."

    authorization_url = url_for(

        "auth.authorize",

        client_id=client.client_id,

        redirect_uri=client.redirect_uri,

        _external=True

    )

    return redirect(authorization_url)


@auth.route("/test_callback")
def test_callback():

    code = request.args.get("code")

    client_id = session.get("client_id")
    client_secret = session.get("client_secret")

    if not client_id or not client_secret:
        return "Client credentials not found in session."

    response = requests.post(
        "http://127.0.0.1:5000/token",
        data={
            "client_id": client_id,
            "client_secret": client_secret,
            "code": code
    }
) 

    token_data = response.json()

    if "access_token" in token_data:

        session["access_token"] = token_data["access_token"]

    else:

        return token_data

    return render_template(
        "oauth_profile.html",
        token_data=token_data
)
  
  
    
@auth.route("/client/protected")
def client_protected():

    access_token = session.get("access_token")

    if not access_token:
        return "No Access Token Found."

    response = requests.get(
        "http://127.0.0.1:5000/api/profile",
        headers={
            "Authorization": f"Bearer {access_token}"
        }
    )

    return response.text


