def login(email, password):
    # Stub logic for login
    if email == 'user@gmail.com' and password == 'User@123':
        return {'authenticated': True, 'redirect': 'homepage'}
    elif email == 'user@gmail.com':
        return {'authenticated': False, 'error': 'Invalid credentials'}
    else:
        return {'authenticated': False, 'error': 'User not found'}


def validate_password(password):
    # Stub logic for password validation
    if len(password) < 6 or password.isdigit():
        return {'valid': False, 'error': 'Password not strong enough'}
    return {'valid': True}


def logout(session):
    # Stub logic for logout
    if session.get('user'):
        return {'logged_out': True, 'redirect': 'login'}
    return {'logged_out': False, 'error': 'No active session'} 