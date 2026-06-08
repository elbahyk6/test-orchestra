import subprocess
import sqlite3

# Vulnérabilité 1 : injection de commande OS
def execute_command(user_input):
    subprocess.call(user_input, shell=True)  # DANGEROUS

# Vulnérabilité 2 : injection SQL
def get_user(username):
    conn = sqlite3.connect("db.sqlite")
    cursor = conn.cursor()
    query = "SELECT * FROM users WHERE name = '" + username + "'"
    cursor.execute(query)  # SQL INJECTION

# Vulnérabilité 3 : mot de passe en dur
PASSWORD = "admin123"  # HARDCODED SECRET

# Vulnérabilité 4 : eval dangereux
def calculate(expression):
    return eval(expression)  # CODE INJECTION