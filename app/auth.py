import hashlib

import streamlit as st

# Demo accounts for the class project. Passwords are stored as SHA-256 hashes.
USERS = {
    "admin": {"hash": "bcf6e8739978244f48a3dc2e4f6602ed41c8948d118407d51ff21c9873bf9d67",
              "name": "Admin", "role": "Administrator"},
    "staff": {"hash": "7448477c642e607e214fc8f12e1e68389c59f142459fea8c074b324acb553100",
              "name": "Staff", "role": "Retention Staff"},
}


def check_login(username, password):
    user = USERS.get(username.strip().lower())
    hashed = hashlib.sha256(password.encode()).hexdigest()
    if user and user["hash"] == hashed:
        return {**user, "username": username.strip().lower()}
    return None


def logout():
    st.session_state.clear()
