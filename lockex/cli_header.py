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
