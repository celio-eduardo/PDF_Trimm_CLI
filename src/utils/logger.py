import logging
import sys
from pathlib import Path

def setup_logger():
    logger = logging.getLogger("pdf_splitter")
    logger.setLevel(logging.DEBUG)
    
    # Limpa handlers existentes se houver
    logger.handlers.clear()
    
    # Formatador de log
    formatter = logging.Formatter(
        "[%(asctime)s] %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    # Handler para arquivo (salva apenas WARNING e ERROR no error.log)
    file_handler = logging.FileHandler("error.log", mode="a", encoding="utf-8")
    file_handler.setLevel(logging.WARNING)
    file_handler.setFormatter(formatter)
    
    # Handler para o console (exibe INFO e acima no stdout)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger

logger = setup_logger()
