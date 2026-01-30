#!/usr/bin/env python3
"""
lockex CLI - Professional file and text encryption tool
"""

import sys
import os
import argparse
import getpass
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich.table import Table
from rich import box

from lockex.core import CryptoEngine
from lockex import __version__


console = Console()


BANNER = """
[cyan]
 ██╗      ██████╗  ██████╗██╗  ██╗███████╗██╗  ██╗
 ██║     ██╔═══██╗██╔════╝██║ ██╔╝██╔════╝╚██╗██╔╝
 ██║     ██║   ██║██║     █████╔╝ █████╗   ╚███╔╝ 
 ██║     ██║   ██║██║     ██╔═██╗ ██╔══╝   ██╔██╗ 
 ███████╗╚██████╔╝╚██████╗██║  ██╗███████╗██╔╝ ██╗
 ╚══════╝ ╚═════╝  ╚═════╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝
[/cyan]
[dim]Secure File & Text Encryption | AES-256-GCM | v{version}[/dim]
"""



def print_banner(quiet: bool = False):
    """Print the tool banner."""
    if not quiet:
        console.print(BANNER.format(version=__version__))


def get_password(confirm: bool = False) -> str:
    """Securely prompt for password."""
    password = getpass.getpass("Enter password: ")
    if confirm:
        password2 = getpass.getpass("Confirm password: ")
        if password != password2:
            console.print("[red]✗[/red] Passwords do not match!")
            sys.exit(1)
    return password


def format_size(size_bytes: int) -> str:
    """Format file size in human-readable format."""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} TB"


def encrypt_text_mode(args):
    """Handle text encryption mode."""
    engine = CryptoEngine()
    
    # Get text input
    if args.text:
        text = args.text
    else:
        console.print("[cyan]Enter text to encrypt (Ctrl+D or Ctrl+Z to finish):[/cyan]")
        try:
            text = sys.stdin.read()
        except KeyboardInterrupt:
            console.print("\n[yellow]⚠[/yellow] Operation cancelled")
            return 1
    
    # Get password
    password = get_password(confirm=True)
    
    # Encrypt
    if not args.quiet:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
            transient=True
        ) as progress:
            task = progress.add_task("Encrypting text...", total=None)
            result = engine.encrypt_text(text, password)
    else:
        result = engine.encrypt_text(text, password)
    
    # Display result
    if not result["success"]:
        console.print(f"[red]✗[/red] Encryption failed: {result['error']}")
        return 1
    
    if args.output:
        # Save to file
        with open(args.output, 'w') as f:
            f.write(result["ciphertext"])
        console.print(f"[green]✓[/green] Encrypted text saved to: [cyan]{args.output}[/cyan]")
    else:
        # Print to console
        console.print("\n[green]✓[/green] Text encrypted successfully!")
        console.print(f"[dim]Algorithm:[/dim] [yellow]{result['algorithm']}[/yellow]")
        console.print(f"[dim]Iterations:[/dim] [yellow]{result['iterations']:,}[/yellow]\n")
        
        panel = Panel(
            result["ciphertext"],
            title="[cyan]Encrypted Text[/cyan]",
            border_style="green",
            box=box.ROUNDED
        )
        console.print(panel)
    
    return 0


def decrypt_text_mode(args):
    """Handle text decryption mode."""
    engine = CryptoEngine()
    
    # Get ciphertext
    if args.text:
        ciphertext = args.text
    elif args.input:
        with open(args.input, 'r') as f:
            ciphertext = f.read().strip()
    else:
        console.print("[cyan]Enter encrypted text:[/cyan]")
        try:
            ciphertext = sys.stdin.read().strip()
        except KeyboardInterrupt:
            console.print("\n[yellow]⚠[/yellow] Operation cancelled")
            return 1
    
    # Get password
    password = getpass.getpass("Enter password: ")
    
    # Decrypt
    if not args.quiet:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
            transient=True
        ) as progress:
            task = progress.add_task("Decrypting text...", total=None)
            result = engine.decrypt_text(ciphertext, password)
    else:
        result = engine.decrypt_text(ciphertext, password)
    
    # Display result
    if not result["success"]:
        console.print(f"[red]✗[/red] {result['error']}")
        return 1
    
    if args.output:
        with open(args.output, 'w') as f:
            f.write(result["plaintext"])
        console.print(f"[green]✓[/green] Decrypted text saved to: [cyan]{args.output}[/cyan]")
    else:
        console.print("\n[green]✓[/green] Text decrypted successfully!\n")
        panel = Panel(
            result["plaintext"],
            title="[cyan]Decrypted Text[/cyan]",
            border_style="green",
            box=box.ROUNDED
        )
        console.print(panel)
    
    return 0


def encrypt_file_mode(args):
    """Handle file encryption mode."""
    engine = CryptoEngine()
    
    # Validate input file
    if not os.path.exists(args.input):
        console.print(f"[red]✗[/red] Input file not found: {args.input}")
        return 1
    
    # Determine output file
    if args.output:
        output_path = args.output
    else:
        output_path = args.input + ".enc"
    
    # Get password
    password = get_password(confirm=True)
    
    # Encrypt
    if not args.quiet:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            console=console
        ) as progress:
            task = progress.add_task("Encrypting file...", total=100)
            progress.update(task, advance=50)
            result = engine.encrypt_file(args.input, output_path, password)
            progress.update(task, advance=50)
    else:
        result = engine.encrypt_file(args.input, output_path, password)
    
    # Display result
    if not result["success"]:
        console.print(f"[red]✗[/red] Encryption failed: {result['error']}")
        return 1
    
    console.print(f"\n[green]✓[/green] File encrypted successfully!")
    
    if args.verbose:
        table = Table(box=box.ROUNDED, show_header=False)
        table.add_column("Property", style="cyan")
        table.add_column("Value", style="green")
        table.add_row("Input File", result["input_file"])
        table.add_row("Output File", result["output_file"])
        table.add_row("Input Size", format_size(result["input_size"]))
        table.add_row("Output Size", format_size(result["output_size"]))
        table.add_row("Algorithm", result["algorithm"])
        table.add_row("KDF Iterations", f"{result['iterations']:,}")
        console.print(table)
    else:
        console.print(f"[dim]Output:[/dim] [cyan]{output_path}[/cyan]")
        console.print(f"[dim]Size:[/dim] [yellow]{format_size(result['input_size'])}[/yellow] → [yellow]{format_size(result['output_size'])}[/yellow]")
    
    return 0


def decrypt_file_mode(args):
    """Handle file decryption mode."""
    engine = CryptoEngine()
    
    # Validate input file
    if not os.path.exists(args.input):
        console.print(f"[red]✗[/red] Input file not found: {args.input}")
        return 1
    
    # Determine output file
    if args.output:
        output_path = args.output
    else:
        # Remove .enc extension if present
        if args.input.endswith('.enc'):
            output_path = args.input[:-4]
        else:
            output_path = args.input + ".dec"
    
    # Get password
    password = getpass.getpass("Enter password: ")
    
    # Decrypt
    if not args.quiet:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            console=console
        ) as progress:
            task = progress.add_task("Decrypting file...", total=100)
            progress.update(task, advance=50)
            result = engine.decrypt_file(args.input, output_path, password)
            progress.update(task, advance=50)
    else:
        result = engine.decrypt_file(args.input, output_path, password)
    
    # Display result
    if not result["success"]:
        console.print(f"[red]✗[/red] {result['error']}")
        return 1
    
    console.print(f"\n[green]✓[/green] File decrypted successfully!")
    
    if args.verbose:
        table = Table(box=box.ROUNDED, show_header=False)
        table.add_column("Property", style="cyan")
        table.add_column("Value", style="green")
        table.add_row("Input File", result["input_file"])
        table.add_row("Output File", result["output_file"])
        table.add_row("Input Size", format_size(result["input_size"]))
        table.add_row("Output Size", format_size(result["output_size"]))
        console.print(table)
    else:
        console.print(f"[dim]Output:[/dim] [cyan]{output_path}[/cyan]")
        console.print(f"[dim]Size:[/dim] [yellow]{format_size(result['output_size'])}[/yellow]")
    
    return 0


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="lockex - Professional file and text encryption tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Encrypt text
  lockex encrypt -t "Secret message"
  echo "Secret" | lockex encrypt
  
  # Decrypt text
  lockex decrypt -t "encrypted_blob..."
  lockex decrypt -i encrypted.txt
  
  # Encrypt file
  lockex encrypt -i document.pdf
  lockex encrypt -i photo.jpg -o photo.encrypted
  
  # Decrypt file
  lockex decrypt -i document.pdf.enc
  lockex decrypt -i photo.encrypted -o photo.jpg

Security:
  - Algorithm: AES-256-GCM (authenticated encryption)
  - Key Derivation: PBKDF2-HMAC-SHA256 (600,000 iterations)
  - Random salt and nonce for each encryption
  - Authenticated encryption prevents tampering
        """
    )
    
    parser.add_argument("--version", action="version", version=f"lockex v{__version__}")
    
    subparsers = parser.add_subparsers(dest="command", help="Command to execute")
    
    # Encrypt command
    encrypt_parser = subparsers.add_parser("encrypt", help="Encrypt text or file")
    encrypt_parser.add_argument("-t", "--text", help="Text to encrypt")
    encrypt_parser.add_argument("-i", "--input", help="Input file to encrypt")
    encrypt_parser.add_argument("-o", "--output", help="Output file path")
    encrypt_parser.add_argument("-v", "--verbose", action="store_true", help="Verbose output")
    encrypt_parser.add_argument("-q", "--quiet", action="store_true", help="Quiet mode")
    
    # Decrypt command
    decrypt_parser = subparsers.add_parser("decrypt", help="Decrypt text or file")
    decrypt_parser.add_argument("-t", "--text", help="Encrypted text to decrypt")
    decrypt_parser.add_argument("-i", "--input", help="Input file to decrypt")
    decrypt_parser.add_argument("-o", "--output", help="Output file path")
    decrypt_parser.add_argument("-v", "--verbose", action="store_true", help="Verbose output")
    decrypt_parser.add_argument("-q", "--quiet", action="store_true", help="Quiet mode")
    
    args = parser.parse_args()
    
    # Show help if no command
    if not args.command:
        parser.print_help()
        return 0
    
    # Print banner
    print_banner(args.quiet)
    
    # Route to appropriate handler
    try:
        if args.command == "encrypt":
            if args.input:
                return encrypt_file_mode(args)
            else:
                return encrypt_text_mode(args)
        elif args.command == "decrypt":
            if args.input:
                # Auto-detect if file contains base64 text or binary data
                try:
                    with open(args.input, 'r', encoding='utf-8') as f:
                        content = f.read().strip()
                        # Check if it looks like base64 (only contains base64 chars)
                        import re
                        if re.match(r'^[A-Za-z0-9+/=]+$', content) and len(content) > 40:
                            # Looks like base64 text encryption - use text decrypt
                            args.text = content
                            return decrypt_text_mode(args)
                except (UnicodeDecodeError, Exception):
                    pass
                # Binary file or text decrypt failed - use file decrypt
                return decrypt_file_mode(args)
            else:
                return decrypt_text_mode(args)
    
    except KeyboardInterrupt:
        console.print("\n[yellow]⚠[/yellow] Operation cancelled by user")
        return 1
    
    except Exception as e:
        console.print(f"[red]✗[/red] Unexpected error: {str(e)}")
        if args.verbose:
            import traceback
            console.print(traceback.format_exc())
        return 1


if __name__ == "__main__":
    sys.exit(main())


