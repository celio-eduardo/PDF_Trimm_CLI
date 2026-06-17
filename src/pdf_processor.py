import os
from pathlib import Path
from typing import Dict, List
import pypdf
from pypdf.errors import PdfReadError

class PDFProcessorError(Exception):
    """Excecao customizada para erros de processamento de PDF."""
    pass

def split_pdf(pdf_path: Path, intervals: List[Dict[str, any]], logger) -> None:
    """
    Processa um PDF, fatiando-o de acordo com os intervalos fornecidos.
    Para cada PDF, cria uma pasta com o mesmo nome do arquivo original (sem .pdf)
    no mesmo diretorio do arquivo de origem, e salva os pedacos la dentro.
    """
    if not pdf_path.exists():
        raise PDFProcessorError(f"Arquivo PDF nao encontrado: {pdf_path.name}")
        
    if not pdf_path.suffix.lower() == ".pdf":
        raise PDFProcessorError(f"O arquivo '{pdf_path.name}' deve ter a extensao '.pdf'.")
        
    try:
        # pypdf faz o lazy loading dos objetos de pagina internamente
        reader = pypdf.PdfReader(pdf_path)
        total_pages = len(reader.pages)
    except PdfReadError as e:
        raise PDFProcessorError(f"O arquivo PDF '{pdf_path.name}' esta corrompido ou e invalido: {str(e)}")
    except PermissionError:
        raise PDFProcessorError(f"Permissao negada ao tentar ler o arquivo: '{pdf_path.name}'")
    except Exception as e:
        raise PDFProcessorError(f"Erro inesperado ao ler o PDF '{pdf_path.name}': {str(e)}")
        
    logger.info(f"Processando arquivo: {pdf_path.name} com {total_pages} paginas")
    
    # Criar pasta de saida com mesmo nome do PDF no mesmo diretorio
    output_dir = pdf_path.parent / pdf_path.stem
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
    except PermissionError:
        raise PDFProcessorError(f"Permissao negada ao tentar criar a pasta de saida: '{output_dir.name}'")
    except Exception as e:
        raise PDFProcessorError(f"Nao foi possivel criar a pasta de saida '{output_dir.name}': {str(e)}")
        
    for item in intervals:
        start_page = item["start"]
        end_page = item["end"]
        section_name = item["name"]
        
        # Se o PDF original possui apenas 1 pagina, qualquer intervalo solicitado
        # (ex: 424-424 ou 1-1) extrai essa unica pagina (indice 0).
        if total_pages == 1:
            logger.info(
                f"PDF com apenas 1 pagina. Mapeando intervalo {start_page}-{end_page} "
                f"para a unica pagina existente."
            )
            display_start = start_page
            display_end = end_page
            extract_start = 0
            extract_end = 0
        else:
            # Valida se o intervalo comeca alem do total de paginas
            if start_page > total_pages:
                logger.warning(
                    f"Intervalo {start_page}-{end_page} ignorado para '{pdf_path.name}': "
                    f"pagina inicial e maior que o total de paginas ({total_pages})."
                )
                continue
                
            display_start = start_page
            display_end = min(end_page, total_pages)
            if display_end < end_page:
                logger.warning(
                    f"Ajustando pagina final de {end_page} para {display_end} "
                    f"para o intervalo '{section_name}' em '{pdf_path.name}'."
                )
            extract_start = start_page - 1
            extract_end = display_end - 1
            
        # Filtra caracteres invalidos para nomes de arquivos
        safe_name = "".join(c for c in section_name if c.isalnum() or c in " _-").strip()
        if not safe_name:
            safe_name = f"intervalo_{display_start}_{display_end}"
            
        # Formata o nome do arquivo resultante
        # Ex: "01-05 - Safe Name.pdf"
        pad_len = max(len(str(total_pages)), len(str(display_start)), len(str(display_end)))
        start_pad = str(display_start).zfill(pad_len)
        end_pad = str(display_end).zfill(pad_len)
        output_filename = f"{start_pad}-{end_pad} - {safe_name}.pdf"
        output_file_path = output_dir / output_filename
        
        logger.info(f"Salvando intervalo {display_start}-{display_end}: {output_filename}")
        
        try:
            writer = pypdf.PdfWriter()
            # Adiciona as paginas (conversao de 1-based para 0-based index)
            for page_num in range(extract_start, extract_end + 1):
                writer.add_page(reader.pages[page_num])
                
            # Salva o arquivo fatiado
            with open(output_file_path, "wb") as out_f:
                writer.write(out_f)
                
        except PermissionError:
            logger.error(
                f"Permissao negada ao tentar salvar o arquivo '{output_filename}' "
                f"na pasta '{output_dir.name}'."
            )
        except Exception as e:
            logger.error(
                f"Erro ao salvar o intervalo {display_start}-{display_end} "
                f"para '{section_name}' em '{pdf_path.name}': {str(e)}"
            )
