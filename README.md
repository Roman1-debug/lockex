# lockex

```
 ██╗      ██████╗  ██████╗██╗  ██╗███████╗██╗  ██╗
 ██║     ██╔═══██╗██╔════╝██║ ██╔╝██╔════╝╚██╗██╔╝
 ██║     ██║   ██║██║     █████╔╝ █████╗   ╚███╔╝ 
 ██║     ██║   ██║██║     ██╔═██╗ ██╔══╝   ██╔██╗ 
 ███████╗╚██████╔╝╚██████╗██║  ██╗███████╗██╔╝ ██╗
 ╚══════╝ ╚═════╝  ╚═════╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝
```

**Secure File & Text Encryption**

A professional encryption tool designed for cybersecurity professionals. Encrypt and decrypt files and text using military-grade AES-256-GCM encryption with PBKDF2 key derivation.

## Security Features

- **AES-256-GCM**: Military-grade authenticated encryption
- **PBKDF2-HMAC-SHA256**: Strong key derivation with 600,000 iterations
- **Random Salt & Nonce**: Unique for each encryption operation
- **Authenticated Encryption**: Prevents tampering and ensures data integrity
- **Secure Password Input**: Hidden password prompts (no echo)
- **No Key Storage**: Passwords are never stored, only derived keys are used

## Features

- **File Encryption**: Encrypt any file type (documents, images, videos, etc.)
- **Text Encryption**: Encrypt text messages and strings
- **Beautiful Output**: Rich, colored terminal output with progress indicators
- **Flexible I/O**: Support for files, stdin/stdout, and direct text input
- **Professional**: Designed to look and feel like real security tools
- **Verbose Mode**: Detailed output showing encryption parameters
- **Quiet Mode**: Minimal output for scripting

## Quick Start

```bash
# Install pipx (if not already installed)
sudo apt install pipx  # Debian/Ubuntu/Kali
# or: brew install pipx  # macOS

# Install lockex
git clone https://github.com/Roman1-debug/lockex.git
cd lockex
pipx install .

# Encrypt a file
echo "Secret data" > myfile.txt
lockex encrypt -i myfile.txt
# Enter password when prompted

# Decrypt the file
lockex decrypt -i myfile.txt.enc
# Enter same password

# Verify
cat myfile.txt.dec
```

## Installation

### Method 1: Using pipx (Recommended - Works on All Systems)

**pipx** installs Python CLI tools in isolated environments, preventing conflicts.

```bash
# Install pipx first (one-time setup)
sudo apt install pipx        # Debian/Ubuntu/Kali
# or: brew install pipx      # macOS
# or: pip install --user pipx  # Any system

# Ensure pipx is in PATH
pipx ensurepath

# Install lockex
git clone https://github.com/Roman1-debug/lockex.git
cd lockex
pipx install .

# Verify installation
lockex --version
```

### Method 2: Using Virtual Environment

```bash
# Clone repository
git clone https://github.com/Roman1-debug/lockex.git
cd lockex

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# or: venv\Scripts\activate  # Windows

# Install
pip install .

# Use it (while venv is activated)
lockex --version
```

### Method 3: Run Directly (No Installation)

```bash
# Clone and install dependencies only
git clone https://github.com/Roman1-debug/lockex.git
cd lockex
pip install -r requirements.txt

# Run directly with Python
python -m lockex.cli --help
python -m lockex.cli encrypt -i myfile.txt
```

### Requirements

- Python 3.8 or higher
- cryptography >= 41.0.0
- rich >= 13.0.0

### Troubleshooting

**Command not found after installation:**

```bash
# If using pipx, ensure PATH is set
pipx ensurepath
source ~/.bashrc  # or restart terminal

# If using venv, activate it first
source venv/bin/activate

# Alternative: Run with Python directly
python -m lockex.cli --help
```

**On modern Linux (externally-managed-environment error):**

Use `pipx` instead of `pip` - it's the recommended way:
```bash
sudo apt install pipx
pipx install .
```

## Usage

### Text Encryption

```bash
# Encrypt text directly
lockex encrypt -t "Secret message"

# Encrypt from stdin
echo "Secret message" | lockex encrypt

# Save encrypted text to file
lockex encrypt -t "Secret" -o encrypted.txt

# Decrypt text
lockex decrypt -t "encrypted_blob..."

# Decrypt from file
lockex decrypt -i encrypted.txt
```

### File Encryption

```bash
# Encrypt a file (creates file.enc)
lockex encrypt -i document.pdf

# Encrypt with custom output name
lockex encrypt -i photo.jpg -o photo.encrypted

# Decrypt a file
lockex decrypt -i document.pdf.enc

# Decrypt with custom output name
lockex decrypt -i photo.encrypted -o photo.jpg
```

### Advanced Options

```bash
# Verbose mode (show encryption details)
lockex encrypt -i file.txt -v

# Quiet mode (no banner, minimal output)
lockex encrypt -i file.txt -q

# Pipe operations
cat secret.txt | lockex encrypt -o encrypted.txt
lockex decrypt -i encrypted.txt | less
```

## Command-Line Options

### Encrypt Command

```
lockex encrypt [options]

Options:
  -t, --text TEXT       Text to encrypt
  -i, --input FILE      Input file to encrypt
  -o, --output FILE     Output file path
  -v, --verbose         Verbose output
  -q, --quiet          Quiet mode (no banner)
```

### Decrypt Command

```
lockex decrypt [options]

Options:
  -t, --text TEXT       Encrypted text to decrypt
  -i, --input FILE      Input file to decrypt
  -o, --output FILE     Output file path
  -v, --verbose         Verbose output
  -q, --quiet          Quiet mode (no banner)
```

## Encryption Details

### Algorithm Specifications

| Component | Specification |
|-----------|--------------|
| Encryption | AES-256-GCM (Galois/Counter Mode) |
| Key Size | 256 bits (32 bytes) |
| Key Derivation | PBKDF2-HMAC-SHA256 |
| KDF Iterations | 600,000 |
| Salt Length | 16 bytes (128 bits) |
| Nonce Length | 12 bytes (96 bits) |
| Authentication Tag | 16 bytes (128 bits) |

### Encrypted File Format

```
[Salt (16 bytes)][Nonce (12 bytes)][Tag (16 bytes)][Ciphertext (variable)]
```

- **Salt**: Random salt for key derivation
- **Nonce**: Random nonce for AES-GCM
- **Tag**: Authentication tag for integrity verification
- **Ciphertext**: Encrypted data

## Output Examples

### Text Encryption
```
✓ Text encrypted successfully!
Algorithm: AES-256-GCM
Iterations: 600,000

╭─────────────── Encrypted Text ───────────────╮
│ gAAAAABh1234...encrypted_blob...5678==       │
╰──────────────────────────────────────────────╯
```

### File Encryption (Verbose)
```
✓ File encrypted successfully!

╭──────────────┬─────────────────────────────╮
│ Input File   │ document.pdf                │
│ Output File  │ document.pdf.enc            │
│ Input Size   │ 2.45 MB                     │
│ Output Size  │ 2.45 MB                     │
│ Algorithm    │ AES-256-GCM                 │
│ KDF Iterations│ 600,000                    │
╰──────────────┴─────────────────────────────╯
```

## Development

### Project Structure

```
lockex/
├── lockex/
│   ├── __init__.py      # Package metadata
│   ├── cli.py           # CLI interface
│   └── core.py          # Encryption engine
├── requirements.txt     # Dependencies
├── setup.py            # Installation script
├── README.md           # This file
├── LICENSE             # MIT License
└── .gitignore          # Git ignore rules
```

### Testing

```bash
# Test text encryption
echo "Hello World" | lockex encrypt -o test.enc
lockex decrypt -i test.enc

# Test file encryption
lockex encrypt -i README.md
lockex decrypt -i README.md.enc -o README_decrypted.md
diff README.md README_decrypted.md
```

## Security Best Practices

1. **Use Strong Passwords**: Minimum 12 characters with mixed case, numbers, and symbols
2. **Never Share Encrypted Files with Passwords**: Send them through separate channels
3. **Verify File Integrity**: Check file sizes and hashes after encryption/decryption
4. **Secure Password Storage**: Use a password manager, never write passwords down
5. **Test Decryption**: Always verify you can decrypt before deleting originals

## Security Warnings

- **Password Recovery**: If you forget your password, your data **CANNOT** be recovered
- **Backup Original Files**: Keep backups until you verify successful decryption
- **Secure Deletion**: Use secure deletion tools for original sensitive files
- **Side-Channel Attacks**: This tool doesn't protect against advanced attacks on the system itself

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Author

**Roman**
- GitHub: [@Roman1-debug](https://github.com/Roman1-debug)

## Contributing

Contributions, issues, and feature requests are welcome!

## Show Your Support

Give a ⭐️ if this project helped you!

---

**Note**: This tool is designed for legitimate security purposes. Always ensure you have the right to encrypt/decrypt the files you're working with. The authors are not responsible for misuse of this tool.

