import os
from dotenv import load_dotenv, dotenv_values

# Load .env file
load_dotenv()

def check_env_keys():
    # dotenv_values returns a dictionary of keys/values in the .env file
    env_vars = dotenv_values(".env")
    
    print("--- Environment Variables Check ---")
    if not env_vars:
        print("⚠️ No .env file found or it is empty.")
        return

    for key in env_vars.keys():
        value = os.getenv(key)
        status = "✅" if value else "❌ (Empty/Missing)"
        print(f"{key}: {status}")
    print("----------------------------------")

if __name__ == "__main__":
    check_env_keys()

