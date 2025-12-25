import json
import base64
import datetime
import argparse
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes

def generate_keys():
    """Generate a new RSA key pair."""
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )
    
    # Save private key
    with open("private.pem", "wb") as f:
        f.write(private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        ))
        
    # Save public key
    public_key = private_key.public_key()
    with open("public.pem", "wb") as f:
        f.write(public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ))
    print("Keys generated: private.pem, public.pem")

def generate_license(machine_id, days_valid):
    """Generate a signed license file."""
    try:
        with open("private.pem", "rb") as f:
            private_key = serialization.load_pem_private_key(f.read(), password=None)
    except FileNotFoundError:
        print("Error: private.pem not found. Run with --gen-keys first.")
        return

    expiry = (datetime.datetime.now() + datetime.timedelta(days=days_valid)).isoformat()
    
    data = {
        "machine_id": machine_id,
        "expiry": expiry,
        "features": ["offline", "pro"]
    }
    
    # Sign data
    payload = json.dumps(data, sort_keys=True).encode()
    signature = private_key.sign(
        payload,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )
    
    data["signature"] = base64.b64encode(signature).decode()
    
    with open("license.json", "w") as f:
        json.dump(data, f, indent=2)
    
    print(f"License generated for {machine_id}, valid until {expiry}")
    print("Saved to license.json")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="License Generator")
    parser.add_argument("--gen-keys", action="store_true", help="Generate new key pair")
    parser.add_argument("--sign", type=str, help="Machine ID to sign for")
    parser.add_argument("--days", type=int, default=365, help="Validity in days")
    
    args = parser.parse_args()
    
    if args.gen_keys:
        generate_keys()
    
    if args.sign:
        generate_license(args.sign, args.days)
