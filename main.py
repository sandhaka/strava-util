import os
import time
import requests

# === SETTINGS ===
CLIENT_ID = "YOUR_CLIENT_ID"
CLIENT_SECRET = "YOUR_SECRET"
REDIRECT_URI = "http://localhost/index.html" # Your callback page (or leave as is)
INPUT_DIR = "/Users/"  # folder with .fit files

AUTH_URL = "https://www.strava.com/oauth/authorize"
TOKEN_URL = "https://www.strava.com/oauth/token"
UPLOAD_URL = "https://www.strava.com/api/v3/uploads"


def get_tokens():
    # Step 1: ask user to authorize
    print("\n👉 Open this URL in your browser and authorize the app:\n")
    print(f"{AUTH_URL}?client_id={CLIENT_ID}&response_type=code&redirect_uri={REDIRECT_URI}&scope=activity:write\n")
    code = input("Paste the 'code' parameter from the redirect URL here: ").strip()

    # Step 2: exchange code for tokens
    response = requests.post(
        TOKEN_URL,
        data={
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "code": code,
            "grant_type": "authorization_code",
        },
    )
    response.raise_for_status()
    tokens = response.json()
    print("\n✅ Authenticated!")
    return tokens


def refresh_access_token(refresh_token):
    response = requests.post(
        TOKEN_URL,
        data={
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "grant_type": "refresh_token",
            "refresh_token": refresh_token,
        },
    )
    response.raise_for_status()
    return response.json()


def upload_fit_file(file_path, access_token):
    with open(file_path, "rb") as f:
        response = requests.post(
            UPLOAD_URL,
            headers={"Authorization": f"Bearer {access_token}"},
            files={"file": (os.path.basename(file_path), f, "application/octet-stream")},
            data={"data_type": "fit"},
        )
    if response.status_code == 201:
        print(f"✅ Uploaded: {file_path}")
    else:
        print(f"❌ Failed: {file_path} -> {response.status_code} {response.text}")


def ask_continue(last_value=None):
    """Ask user how many uploads to continue before pausing again."""
    while True:
        txt = f"\n⏸ How many activities should I upload before asking again?"
        if last_value:
            txt += f" (Enter to repeat {last_value}) "
        n = input(txt + " ").strip()
        if not n and last_value:
            return last_value
        try:
            val = int(n)
            if val > 0:
                return val
        except ValueError:
            pass
        print("Please enter a positive number.")


def main():
    # Get access + refresh tokens interactively
    tokens = get_tokens()
    access_token = tokens["access_token"]
    refresh_token = tokens["refresh_token"]

    # Collect .fit files and sort by size (biggest first)
    files = [
        (f, os.path.getsize(os.path.join(INPUT_DIR, f)))
        for f in os.listdir(INPUT_DIR)
        if f.lower().endswith(".fit")
    ]
    files.sort(key=lambda x: x[1], reverse=True)

    print(f"\nFound {len(files)} FIT files to upload (largest first).\n")

    # Start interactive pacing
    uploads_until_pause = 1  # first pause always after the first file
    counter = 0
    last_value = None

    for i, (fname, size) in enumerate(files, start=1):
        fpath = os.path.join(INPUT_DIR, fname)

        # Refresh access token occasionally
        if i % 90 == 0:  # refresh every ~90 uploads
            tokens = refresh_access_token(refresh_token)
            access_token = tokens["access_token"]
            refresh_token = tokens["refresh_token"]

        upload_fit_file(fpath, access_token)
        counter += 1
        time.sleep(1)  # be gentle with API
        print(f"Progress: {i}/{len(files)} ({size/1024:.1f} KB)")

        # Pause checkpoint
        if counter >= uploads_until_pause:
            uploads_until_pause = ask_continue(last_value)
            last_value = uploads_until_pause
            counter = 0

    print("\n🎉 Done uploading!")


if __name__ == "__main__":
    main()