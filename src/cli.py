import sys
import argparse
from pathlib import Path
from src.utils.logger import logger
from src.config_parser import parse_config_file, ConfigParserError
from src.pdf_processor import split_pdf, PDFProcessorError

def main_cli():
    parser = argparse.ArgumentParser(
        description="Splitter de PDF Inteligente e Robusto - Fatiador de PDFs via arquivo de configuracao."
    )
    parser.add_argument(
        "config_file",
        nargs="?",
        default="config.txt",
        help="Caminho para o arquivo de configuracao .txt (Padrao: config.txt)"
    )
    
    args = parser.parse_args()
    config_path = Path(args.config_file)
    
    logger.info(f"Iniciando processamento com o arquivo de configuracao: {config_path.name}")
    
    try:
        config_data = parse_config_file(config_path)
    except ConfigParserError as e:
        logger.error(f"Erro de configuracao: {str(e)}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Erro inesperado ao ler a configuracao: {str(e)}")
        sys.exit(1)
        
    success_count = 0
    failure_count = 0
    
    for pdf_path, intervals in config_data.items():
        try:
            split_pdf(pdf_path, intervals, logger)
            success_count += 1
        except PDFProcessorError as e:
            logger.error(f"Erro ao processar PDF '{pdf_path.name}': {str(e)}")
            failure_count += 1
        except Exception as e:
            logger.error(f"Erro inesperado no PDF '{pdf_path.name}': {str(e)}")
            failure_count += 1
            
    logger.info("Fim do processamento.")
    logger.info(f"Arquivos PDF processados com sucesso: {success_count}")
    if failure_count > 0:
        logger.warning(f"Arquivos PDF com falhas: {failure_count}")
        sys.exit(1)
    else:
        sys.exit(0)

if __name__ == "__main__":
    main_cli()
