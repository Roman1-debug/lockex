"""
Core encryption/decryption functionality for lockex.
Uses AES-256-GCM with PBKDF2 key derivation.
"""

import os
import base64
import secrets
from typing import Dict, Any, Union
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend

# Constants
SALT_LEN = 16
NONCE_LEN = 12
TAG_LEN = 16
KDF_ITERATIONS = 600000  # Strong PBKDF2 iterations


class CryptoEngine:
    """AES-256-GCM encryption engine with PBKDF2 key derivation."""
    
    def __init__(self):
        self.backend = default_backend()
    
    def generate_salt(self, length: int = SALT_LEN) -> bytes:
        """Generate cryptographically secure random salt."""
        return secrets.token_bytes(length)
    
    def derive_key(self, password: str, salt: bytes, iterations: int = KDF_ITERATIONS) -> bytes:
        """Derive encryption key from password using PBKDF2-HMAC-SHA256."""
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,  # 256 bits for AES-256
            salt=salt,
            iterations=iterations,
            backend=self.backend
        )
        return kdf.derive(password.encode())
    
    def _pack_blob(self, salt: bytes, nonce: bytes, tag: bytes, ciphertext: bytes) -> str:
        """Pack encrypted components into single base64 string."""
        return base64.b64encode(salt + nonce + tag + ciphertext).decode("utf-8")
    
    def _unpack_blob(self, blob_b64: str):
        """Unpack base64 blob into encrypted components."""
        data = base64.b64decode(blob_b64)
        salt = data[:SALT_LEN]
        nonce = data[SALT_LEN:SALT_LEN + NONCE_LEN]
        tag = data[SALT_LEN + NONCE_LEN:SALT_LEN + NONCE_LEN + TAG_LEN]
        ciphertext = data[SALT_LEN + NONCE_LEN + TAG_LEN:]
        return salt, nonce, tag, ciphertext
    
    # Text encryption/decryption
    def encrypt_text(self, text: str, password: str) -> Dict[str, Any]:
        """
        Encrypt text using AES-256-GCM.
        
        Args:
            text: Plaintext to encrypt
            password: Encryption password
        
        Returns:
            Dictionary with encrypted data and metadata
        """
        try:
            salt = self.generate_salt()
            key = self.derive_key(password, salt)
            nonce = secrets.token_bytes(NONCE_LEN)
            
            cipher = Cipher(algorithms.AES(key), modes.GCM(nonce), backend=self.backend)
            encryptor = cipher.encryptor()
            ciphertext = encryptor.update(text.encode()) + encryptor.finalize()
            tag = encryptor.tag
            
            return {
                "success": True,
                "ciphertext": self._pack_blob(salt, nonce, tag, ciphertext),
                "algorithm": "AES-256-GCM",
                "iterations": KDF_ITERATIONS,
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def decrypt_text(self, ciphertext: str, password: str) -> Dict[str, Any]:
        """
        Decrypt text encrypted with AES-256-GCM.
        
        Args:
            ciphertext: Base64 encrypted blob
            password: Decryption password
        
        Returns:
            Dictionary with decrypted plaintext or error
        """
        try:
            salt, nonce, tag, ct = self._unpack_blob(ciphertext)
            key = self.derive_key(password, salt)
            
            cipher = Cipher(algorithms.AES(key), modes.GCM(nonce, tag), backend=self.backend)
            decryptor = cipher.decryptor()
            plaintext = decryptor.update(ct) + decryptor.finalize()
            
            return {"success": True, "plaintext": plaintext.decode()}
        except Exception as e:
            return {"success": False, "error": "Decryption failed (wrong password or corrupted data)"}
    
    # File encryption/decryption
    def encrypt_file(self, input_path: str, output_path: str, password: str) -> Dict[str, Any]:
        """
        Encrypt a file using AES-256-GCM.
        
        Args:
            input_path: Path to file to encrypt
            output_path: Path to save encrypted file
            password: Encryption password
        
        Returns:
            Dictionary with encryption results
        """
        try:
            # Read input file
            with open(input_path, "rb") as f:
                plaintext = f.read()
            
            # Encrypt
            salt = self.generate_salt()
            key = self.derive_key(password, salt)
            nonce = secrets.token_bytes(NONCE_LEN)
            
            cipher = Cipher(algorithms.AES(key), modes.GCM(nonce), backend=self.backend)
            encryptor = cipher.encryptor()
            ciphertext = encryptor.update(plaintext) + encryptor.finalize()
            tag = encryptor.tag
            
            # Write encrypted file
            with open(output_path, "wb") as f:
                f.write(salt + nonce + tag + ciphertext)
            
            return {
                "success": True,
                "input_file": input_path,
                "output_file": output_path,
                "input_size": len(plaintext),
                "output_size": len(salt + nonce + tag + ciphertext),
                "algorithm": "AES-256-GCM",
                "iterations": KDF_ITERATIONS,
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def decrypt_file(self, input_path: str, output_path: str, password: str) -> Dict[str, Any]:
        """
        Decrypt a file encrypted with AES-256-GCM.
        
        Args:
            input_path: Path to encrypted file
            output_path: Path to save decrypted file
            password: Decryption password
        
        Returns:
            Dictionary with decryption results
        """
        try:
            # Read encrypted file
            with open(input_path, "rb") as f:
                data = f.read()
            
            # Unpack
            salt = data[:SALT_LEN]
            nonce = data[SALT_LEN:SALT_LEN + NONCE_LEN]
            tag = data[SALT_LEN + NONCE_LEN:SALT_LEN + NONCE_LEN + TAG_LEN]
            ciphertext = data[SALT_LEN + NONCE_LEN + TAG_LEN:]
            
            # Decrypt
            key = self.derive_key(password, salt)
            cipher = Cipher(algorithms.AES(key), modes.GCM(nonce, tag), backend=self.backend)
            decryptor = cipher.decryptor()
            plaintext = decryptor.update(ciphertext) + decryptor.finalize()
            
            # Write decrypted file
            with open(output_path, "wb") as f:
                f.write(plaintext)
            
            return {
                "success": True,
                "input_file": input_path,
                "output_file": output_path,
                "input_size": len(data),
                "output_size": len(plaintext),
            }
        except Exception as e:
            return {"success": False, "error": "Decryption failed (wrong password or corrupted file)"}

