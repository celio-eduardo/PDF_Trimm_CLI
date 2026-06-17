import sys
import argparse
import re
from pathlib import Path
import pypdf
from src.utils.logger import logger
from src.config_parser import parse_config_file, ConfigParserError
from src.pdf_processor import split_pdf, PDFProcessorError

def run_interactive_mode(pdf_path: Path):
    """
    Executa o modo interativo para fatiar um PDF diretamente pelo terminal.
    """
    if not pdf_path.exists():
        logger.error(f"Arquivo PDF nao encontrado: {pdf_path.name}")
        sys.exit(1)
        
    try:
        reader = pypdf.PdfReader(pdf_path)
        total_pages = len(reader.pages)
    except Exception as e:
        logger.error(f"Erro ao ler o arquivo PDF '{pdf_path.name}': {str(e)}")
        sys.exit(1)
        
    print("--- Modo Interativo ---")
    print(f"Arquivo: {pdf_path.name}")
    print(f"Total de paginas: {total_pages}")
    print(f"A saida sera salva na pasta: {pdf_path.parent / pdf_path.stem}")
    print("Digite o intervalo e o nome (ex: '424-424 = Nome Tal' ou '424 = Nome Tal')")
    print("Digite 'sair' para encerrar.")
    print("-" * 30)
    
    interval_pattern = re.compile(r"^(\d+)(?:-(\d+))?\s*=\s*(.+)$")
    
    while True:
        try:
            user_input = input("Adicionar intervalo > ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nSaindo...")
            break
            
        if user_input.lower() in ("sair", "exit", "quit"):
            print("Encerrando modo interativo.")
            break
            
        if not user_input:
            continue
            
        match = interval_pattern.match(user_input)
        if not match:
            print("Formato invalido. Use 'inicio-fim = Nome' ou 'pagina = Nome' (sem acentos).")
            continue
            
        start_str = match.group(1)
        end_str = match.group(2)
        title = match.group(3).strip()
        
        try:
            start_page = int(start_str)
            end_page = int(end_str) if end_str is not None else start_page
        except ValueError:
            print("Numeros de pagina invalidos.")
            continue
            
        if start_page <= 0 or end_page <= 0:
            print("Os numeros de pagina devem ser maiores que zero.")
            continue
            
        if start_page > end_page:
            print(f"Pagina inicial ({start_page}) nao pode ser maior que a pagina final ({end_page}).")
            continue
            
        interval = {"start": start_page, "end": end_page, "name": title}
        try:
            split_pdf(pdf_path, [interval], logger)
            print("Intervalo processado com sucesso!")
        except Exception as e:
            print(f"Erro ao processar intervalo: {str(e)}")

def main_cli():
    parser = argparse.ArgumentParser(
        description="Splitter de PDF Inteligente e Robusto - Fatiador de PDFs via arquivo de configuracao."
    )
    parser.add_argument(
        "config_file",
        nargs="?",
        default="config.txt",
        help="Caminho para o arquivo de configuracao ou PDF (Padrao: config.txt)"
    )
    
    args = parser.parse_args()
    input_path = Path(args.config_file)
    
    if input_path.suffix.lower() == ".pdf":
        logger.info(f"Iniciando modo interativo para o arquivo: {input_path.name}")
        run_interactive_mode(input_path)
        sys.exit(0)
        
    logger.info(f"Iniciando processamento com o arquivo de configuracao: {input_path.name}")
    
    try:
        config_data = parse_config_file(input_path)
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
