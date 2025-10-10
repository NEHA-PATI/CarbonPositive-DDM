# src/utils/ipfs_pinata.py
import requests
import os

PINATA_BASE = "https://api.pinata.cloud"
PINATA_KEY = os.getenv("PINATA_API_KEY")
PINATA_SECRET = os.getenv("PINATA_SECRET_API_KEY")

def pin_file_to_pinata(filepath):
    """
    Pin a local file to Pinata using their REST API.
    Returns CID on success.
    """
    if not PINATA_KEY or not PINATA_SECRET:
        raise RuntimeError("Pinata API keys not set in env variables")

    url = PINATA_BASE + "/pinning/pinFileToIPFS"
    headers = {"pinata_api_key": PINATA_KEY, "pinata_secret_api_key": PINATA_SECRET}
    with open(filepath, "rb") as fh:
        files = {"file": (os.path.basename(filepath), fh)}
        resp = requests.post(url, files=files, headers=headers)
    resp.raise_for_status()
    data = resp.json()
    return data.get("IpfsHash")
