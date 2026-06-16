import sys
from pathlib import Path

# Adiciona o diretorio atual ao sys.path para garantir importacoes corretas
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.cli import main_cli

if __name__ == "__main__":
    main_cli()
