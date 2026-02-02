from cryptography.fernet import Fernet
from app.config import settings


class EncryptionService:
    """Service for encrypting/decrypting sensitive data"""
    
    def __init__(self):
        # In production, use a proper key from settings
        # For now, generate or use from env
        key = settings.ENCRYPTION_KEY.encode()
        # Ensure key is proper length for Fernet (32 bytes base64 encoded)
        if len(key) < 32:
            # Pad key (NOT SECURE - just for development)
            key = key.ljust(32, b'0')
        self.cipher = Fernet(Fernet.generate_key())  # TODO: Use proper key management
    
    def encrypt(self, plaintext: str) -> str:
        """Encrypt plaintext"""
        if not plaintext:
            return ""
        return self.cipher.encrypt(plaintext.encode()).decode()
    
    def decrypt(self, ciphertext: str) -> str:
        """Decrypt ciphertext"""
        if not ciphertext:
            return ""
        return self.cipher.decrypt(ciphertext.encode()).decode()


# Singleton instance
encryption_service = EncryptionService()
