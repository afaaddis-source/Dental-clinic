from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from flask_babel import gettext as _
from werkzeug.security import check_password_hash, generate_password_hash
from functools import wraps
import os
from models import User
from app import db

auth_bp = Blueprint('auth', __name__)

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        # Check against admin password from environment
        admin_password = os.environ.get('ADMIN_PASSWORD', 'admin123')
        
        if username == 'admin' and password == admin_password:
            session['user_id'] = 'admin'
            session['username'] = 'admin'
            flash(_('Login successful'), 'success')
            return redirect(url_for('main.dashboard'))
        else:
            # Check against database users
            user = User.query.filter_by(username=username).first()
            if user and check_password_hash(user.password_hash, password):
                session['user_id'] = user.id
                session['username'] = user.username
                flash(_('Login successful'), 'success')
                return redirect(url_for('main.dashboard'))
            else:
                flash(_('Invalid username or password'), 'error')
    
    return render_template('login.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash(_('You have been logged out'), 'info')
    return redirect(url_for('main.booking'))
