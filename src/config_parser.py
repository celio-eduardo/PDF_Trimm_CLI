import re
from pathlib import Path
from typing import Dict, List

class ConfigParserError(Exception):
    """Excecao customizada para erros de parsing de configuracao."""
    pass

def parse_config_file(config_path: Path) -> Dict[Path, List[Dict[str, any]]]:
    """
    Realiza o parsing do arquivo de configuracao .txt.
    Retorna um dicionario onde as chaves sao caminhos dos arquivos PDF
    e os valores sao listas de intervalos com seus respectivos nomes.
    """
    if not config_path.exists():
        raise ConfigParserError(f"Arquivo de configuracao nao encontrado: {config_path.name}")
        
    config_data: Dict[Path, List[Dict[str, any]]] = {}
    current_pdf_path: Path = None
    
    # Regex para capturar cabeçalhos do tipo [arquivo.pdf]
    pdf_header_pattern = re.compile(r"^\[(.+?)\]$")
    
    # Regex para capturar linhas de intervalo do tipo 01-05 = Titulo ou 05 = Titulo
    interval_pattern = re.compile(r"^(\d+)(?:-(\d+))?\s*=\s*(.+)$")
    
    try:
        with open(config_path, "r", encoding="utf-8") as file:
            lines = file.readlines()
    except UnicodeDecodeError:
        try:
            with open(config_path, "r", encoding="latin-1") as file:
                lines = file.readlines()
        except Exception as e:
            raise ConfigParserError(f"Erro ao ler o arquivo de configuracao: {str(e)}")
    except Exception as e:
        raise ConfigParserError(f"Erro ao ler o arquivo de configuracao: {str(e)}")

    for line_idx, line in enumerate(lines, 1):
        # Remove comentarios iniciados com #
        clean_line = line.split("#")[0].strip()
        if not clean_line:
            continue
            
        # Verifica se e o cabecalho de um PDF
        header_match = pdf_header_pattern.match(clean_line)
        if header_match:
            pdf_name = header_match.group(1).strip()
            
            if not pdf_name.lower().endswith(".pdf"):
                raise ConfigParserError(
                    f"Linha {line_idx}: O arquivo '{pdf_name}' deve ter a extensao '.pdf'."
                )
            
            # Resolve o caminho do PDF
            pdf_path = Path(pdf_name)
            if not pdf_path.is_absolute():
                # Tenta relativo ao diretorio do arquivo de configuracao
                rel_to_config = config_path.parent / pdf_path
                if rel_to_config.exists():
                    pdf_path = rel_to_config.resolve()
                else:
                    # Tenta relativo ao diretorio atual de execucao (CWD)
                    pdf_path = pdf_path.resolve()
            else:
                pdf_path = pdf_path.resolve()
                
            # Verifica se o arquivo PDF existe
            if not pdf_path.exists():
                raise ConfigParserError(
                    f"Linha {line_idx}: Arquivo PDF nao encontrado: {pdf_name}"
                )
                
            current_pdf_path = pdf_path
            if current_pdf_path not in config_data:
                config_data[current_pdf_path] = []
            continue
            
        # Verifica se e um mapeamento de intervalo
        interval_match = interval_pattern.match(clean_line)
        if interval_match:
            if current_pdf_path is None:
                raise ConfigParserError(
                    f"Linha {line_idx}: Intervalo definido antes de especificar um arquivo PDF."
                )
                
            start_str = interval_match.group(1)
            end_str = interval_match.group(2)
            title = interval_match.group(3).strip()
            
            try:
                start_page = int(start_str)
                # Se nao houver pagina final (ex: "05 = Titulo"), considera pagina final igual a inicial
                end_page = int(end_str) if end_str is not None else start_page
            except ValueError:
                raise ConfigParserError(
                    f"Linha {line_idx}: Numeros de pagina invalidos '{start_str}' ou '{end_str}'."
                )
                
            if start_page <= 0 or end_page <= 0:
                raise ConfigParserError(
                    f"Linha {line_idx}: Os numeros de pagina devem ser maiores que zero."
                )
                
            if start_page > end_page:
                raise ConfigParserError(
                    f"Linha {line_idx}: Pagina inicial ({start_page}) nao pode ser maior que a pagina final ({end_page})."
                )
                
            config_data[current_pdf_path].append({
                "start": start_page,
                "end": end_page,
                "name": title
            })
            continue
            
        # Se nao for cabecalho, intervalo, comentario ou linha em branco, e sintaxe invalida
        raise ConfigParserError(
            f"Linha {line_idx}: Sintaxe invalida no arquivo de configuracao: '{clean_line}'"
        )
        
    if not config_data:
        raise ConfigParserError("Nenhum arquivo PDF ou intervalo de paginas foi configurado.")
        
    return config_data
