import os
import msal
from flask import Blueprint, redirect, request, session, url_for, jsonify

azure_bp = Blueprint('azure_bp', __name__, url_prefix='/auth')

# -------------------------------
# Configuración desde .env
# -------------------------------
CLIENT_ID = os.getenv('AZURE_CLIENT_ID')
CLIENT_SECRET = os.getenv('AZURE_CLIENT_SECRET')
TENANT_ID = os.getenv('AZURE_TENANT_ID')
AUTHORITY = f"https://login.microsoftonline.com/{TENANT_ID}"
REDIRECT_URI = os.getenv('AZURE_REDIRECT_URI')

# ⚡ Solo scopes permitidos (MSAL añade automáticamente profile, openid y offline_access)
SCOPES = os.getenv("AZURE_SCOPES", "User.Read").split()



# -------------------------------
# Iniciar sesión con Microsoft
# -------------------------------
@azure_bp.route('/login')
def login_azure():
    try:
        msal_app = msal.ConfidentialClientApplication(
            CLIENT_ID,
            authority=AUTHORITY,
            client_credential=CLIENT_SECRET
        )
        auth_url = msal_app.get_authorization_request_url(
            SCOPES,
            redirect_uri=REDIRECT_URI
        )
        return redirect(auth_url)
    except Exception as e:
        print("⚠️ Error generando URL de login Microsoft:", str(e))
        return jsonify({"error": str(e)}), 500


# -------------------------------
# Callback después del login
# -------------------------------
@azure_bp.route('/redirect')
def azure_callback():
    try:
        # Importar modelos y db aquí para evitar circular imports
        from .models import Usuario
        from . import db

        code = request.args.get("code")
        if not code:
            return jsonify({"error": "Código de autenticación no recibido"}), 400

        msal_app = msal.ConfidentialClientApplication(
            CLIENT_ID,
            authority=AUTHORITY,
            client_credential=CLIENT_SECRET
        )

        result = msal_app.acquire_token_by_authorization_code(
            code,
            scopes=SCOPES,
            redirect_uri=REDIRECT_URI
        )

        if "id_token_claims" not in result:
            return jsonify({"error": "Error al obtener token"}), 401

        user_data = result["id_token_claims"]
        email = user_data.get("preferred_username")
        nombre = user_data.get("name")

        if not email:
            return jsonify({"error": "No se pudo obtener el email del usuario"}), 400

        # Crear o actualizar usuario en DB
        usuario = Usuario.query.filter_by(email=email).first()
        if not usuario:
            usuario = Usuario(nombre=nombre, email=email, rol="user")
            db.session.add(usuario)
            db.session.commit()
            print(f"✅ Usuario {email} creado en la base de datos")
        else:
            print(f"⚙️ Usuario {email} ya existe")

        # Guardar datos del usuario en sesión
        session["usuario"] = {
            "id": usuario.id,
            "nombre": usuario.nombre,
            "rol": usuario.rol
        }

        # Redirigir a la página principal o dashboard
        return redirect(url_for("main_bp.mis_cursos_page"))

    except Exception as e:
        print("⚠️ Error en login Microsoft:", str(e))
        return jsonify({"error": str(e)}), 500
