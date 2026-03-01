import hashlib

def generate_nexus_code(hw_id):
    # Salt MUST match the one in nexus LicenseService
    salt = "NEXUS_ULTRA_SECRET_2026_PRO"
    combined = f"{hw_id}{salt}"
    activation_hash = hashlib.sha256(combined.encode()).hexdigest().upper()[:20]
    return "-".join(activation_hash[i:i+5] for i in range(0, 20, 5))

if __name__ == "__main__":
    print("-" * 35)
    print("NEXUS FINANCE - ACTIVATION GENERATOR")
    print("-" * 35)
    hwid = input("Enter Client Nexus HWID: ").strip()
    if hwid:
        code = generate_nexus_code(hwid)
        print(f"\nGenerated Activation Code: {code}")
        print("-" * 35)
    else:
        print("Invalid Hardware ID.")
