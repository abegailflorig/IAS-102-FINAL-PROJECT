import requests
import time

BASE_URL = "http://127.0.0.1:5000"

# WEAK PASSWORD TEST

def weak_password_attack():

    print(" WEAK PASSWORD ATTACK")

    insecure = requests.post(
        f"{BASE_URL}/api/insecure/register",
        json={
            "username": "weakuser",
            "password": "1234"
        }
    )

    print("INSECURE REGISTER:")
    print(insecure.json())

    secure = requests.post(
        f"{BASE_URL}/api/secure/register",
        json={
            "username": "secureuser",
            "password": "1234"
        }
    )

    print("\nSECURE REGISTER:")
    print(secure.json())

# BRUTE FORCE ATTACK

def brute_force(endpoint, username, wordlist):

    print(" BRUTE FORCE ATTACK")

    for password in wordlist:

        response = requests.post(
            f"{BASE_URL}{endpoint}",
            json={
                "username": username,
                "password": password
            }
        )

        print(f"Trying -> {password}")

        try:
            data = response.json()
            print(data)

            if response.status_code == 200:
                print(f"\nPASSWORD FOUND: {password}")
                break

            if response.status_code == 429:
                print("\nACCOUNT LOCKED")
                break

        except:
            print("Invalid response")

        time.sleep(0.5)

# MAIN

if __name__ == "__main__":

    weak_password_attack()

    # Create demo user
    requests.post(
        f"{BASE_URL}/api/insecure/register",
        json={
            "username": "admin",
            "password": "password123"
        }
    )

    requests.post(
        f"{BASE_URL}/api/secure/register",
        json={
            "username": "secureadmin",
            "password": "StrongPass1!"
        }
    )

    common_passwords = [
        "123456",
        "admin",
        "password",
        "password123",
        "StrongPass1!"
    ]

    # Attack insecure system
    brute_force(
        "/api/insecure/login",
        "admin",
        common_passwords
    )

    # Attack secure system
    brute_force(
        "/api/secure/login",
        "secureadmin",
        common_passwords
    )