from flask import Flask, request
app = Flask(__name__)

@app.route('/login', methods=['POST'])
def login():
    if request.form.get('username') == 'ankaa' and request.form.get('password') == 'Pastel':
        return 'Welcome to DVWA'
    return 'Login failed'

app.run(port=8080)
