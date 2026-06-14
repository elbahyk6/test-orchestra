import subprocess
import sqlite3
import hashlib
import os
import pickle  # Ajouté pour la désérialisation non sécurisée
import flask   # Ajouté pour simuler un vrai flux web (Source -> Sink)

app = flask.Flask(__name__)

# =====================================================================
# 1. INJECTION DE COMMANDE OS (Semgrep : python.lang.security.audit)
# =====================================================================
def execute_command(user_input):
    # Changement : subprocess.call avec shell=True est détecté, 
    # mais os.system() et subprocess.Popen(..., shell=True) déclenchent encore plus de règles.
    os.system(user_input)  # CRITICAL: Command Injection
    subprocess.Popen(user_input, shell=True, stdout=subprocess.PIPE)  # CRITICAL

# =====================================================================
# 2. INJECTION SQL (Semgrep : python.sqlite.security.audit)
# =====================================================================
def get_user(username):
    conn = sqlite3.connect("db.sqlite")
    cursor = conn.cursor()
    # Utilisation du f-string ou du .format(), très traqués par Semgrep
    query = f"SELECT * FROM users WHERE name = '{username}'"
    cursor.execute(query)  # CRITICAL: SQL Injection

# =====================================================================
# 3. SECRETS EN DUR & CRYPTO FAIBLE (Semgrep : python.crypto.security)
# =====================================================================
# Semgrep cherche des patterns comme API_KEY, SECRET_KEY, PASSWORD, TOKEN
PASSWORD = "admin_super_secret_123"  
AWS_SECRET_KEY = "AKIAIOSFODNN7EXAMPLE"  # Déclenche les scanners de secrets d'infra

def hash_password_weak(password):
    # Utilisation de MD5 ou SHA1 : détecté immédiatement comme algorithme obsolète
    return hashlib.md5(password.encode()).hexdigest()  # WARNING: Weak Hash

# =====================================================================
# 4. INJECTION DE CODE & DÉSÉRIALISATION (Semgrep : python.lang.security)
# =====================================================================
def calculate(expression):
    return eval(expression)  # CRITICAL: Code Injection

def load_user_data(pickled_data):
    # L'utilisation de pickle.loads sur une entrée utilisateur est une faille critique de RCE
    return pickle.loads(pickled_data)  # CRITICAL: Insecure Deserialization

# =====================================================================
# 5. SÉCURITÉ WEB / XSS & COOKIES (Semgrep : python.flask.security)
# =====================================================================
@app.route('/profile')
def view_profile():
    user_input = flask.request.args.get('name', '')
    
    # Rendu de template HTML brut sans échappement -> Faille XSS (Cross-Site Scripting)
    response = flask.make_response(f"<h1>Welcome {user_input}</h1>") # WARNING: XSS
    
    # Cookie sans attributs de sécurité (HttpOnly, Secure)
    response.set_cookie("session_id", "12345")  # WARNING: Insecure Cookie
    return response

if __name__ == "__main__":
    # Lancer Flask en mode Debug permet l'exécution de code à distance si exposé
    app.run(debug=True, host="0.0.0.0")  # WARNING: Debug Mode Active
