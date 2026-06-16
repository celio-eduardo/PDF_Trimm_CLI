import pytest
from pathlib import Path
from src.config_parser import parse_config_file, ConfigParserError

def test_missing_config_file():
    config_path = Path("this_file_does_not_exist.txt")
    with pytest.raises(ConfigParserError) as excinfo:
        parse_config_file(config_path)
    assert "Arquivo de configuracao nao encontrado" in str(excinfo.value)

def test_valid_config_parsing(tmp_path):
    # Cria arquivos PDF ficticios para passar na checagem de existencia
    pdf1 = tmp_path / "arquivo1.pdf"
    pdf2 = tmp_path / "arquivo2.pdf"
    pdf1.touch()
    pdf2.touch()
    
    config_content = f"""
    # Comentario inicial
    [{pdf1.name}]
    01-05 = Introducao  # Comentario de linha
    05-12 = Capitulo 1
    08 = Pagina Solo
    
    [{pdf2.name}]
    10-15 = Conclusao
    """
    config_file = tmp_path / "config.txt"
    config_file.write_text(config_content, encoding="utf-8")
    
    parsed_data = parse_config_file(config_file)
    
    # Verifica se os caminhos foram resolvidos
    resolved_pdf1 = pdf1.resolve()
    resolved_pdf2 = pdf2.resolve()
    
    assert resolved_pdf1 in parsed_data
    assert resolved_pdf2 in parsed_data
    
    intervals1 = parsed_data[resolved_pdf1]
    assert len(intervals1) == 3
    assert intervals1[0] == {"start": 1, "end": 5, "name": "Introducao"}
    assert intervals1[1] == {"start": 5, "end": 12, "name": "Capitulo 1"}
    assert intervals1[2] == {"start": 8, "end": 8, "name": "Pagina Solo"}
    
    intervals2 = parsed_data[resolved_pdf2]
    assert len(intervals2) == 1
    assert intervals2[0] == {"start": 10, "end": 15, "name": "Conclusao"}

def test_invalid_extension(tmp_path):
    config_content = """
    [arquivo_invalido.txt]
    01-05 = Teste
    """
    config_file = tmp_path / "config.txt"
    config_file.write_text(config_content, encoding="utf-8")
    
    with pytest.raises(ConfigParserError) as excinfo:
        parse_config_file(config_file)
    assert "deve ter a extensao '.pdf'" in str(excinfo.value)

def test_missing_pdf_file(tmp_path):
    config_content = """
    [nao_existe.pdf]
    01-05 = Teste
    """
    config_file = tmp_path / "config.txt"
    config_file.write_text(config_content, encoding="utf-8")
    
    with pytest.raises(ConfigParserError) as excinfo:
        parse_config_file(config_file)
    assert "Arquivo PDF nao encontrado" in str(excinfo.value)

def test_interval_before_header(tmp_path):
    config_content = """
    01-05 = Introducao
    """
    config_file = tmp_path / "config.txt"
    config_file.write_text(config_content, encoding="utf-8")
    
    with pytest.raises(ConfigParserError) as excinfo:
        parse_config_file(config_file)
    assert "Intervalo definido antes de especificar" in str(excinfo.value)

def test_invalid_interval_values(tmp_path):
    pdf = tmp_path / "teste.pdf"
    pdf.touch()
    
    # Caso 1: Pagina inicial > Pagina final
    config_content_1 = f"""
    [{pdf.name}]
    05-02 = Inverso
    """
    config_file_1 = tmp_path / "config1.txt"
    config_file_1.write_text(config_content_1, encoding="utf-8")
    with pytest.raises(ConfigParserError) as excinfo:
        parse_config_file(config_file_1)
    assert "nao pode ser maior que a pagina final" in str(excinfo.value)
    
    # Caso 2: Pagina zero ou negativa
    config_content_2 = f"""
    [{pdf.name}]
    00-05 = Invalido
    """
    config_file_2 = tmp_path / "config2.txt"
    config_file_2.write_text(config_content_2, encoding="utf-8")
    with pytest.raises(ConfigParserError) as excinfo:
        parse_config_file(config_file_2)
    assert "maiores que zero" in str(excinfo.value)

def test_invalid_syntax(tmp_path):
    pdf = tmp_path / "teste.pdf"
    pdf.touch()
    
    config_content = f"""
    [{pdf.name}]
    Linha invalida sem formato correto
    """
    config_file = tmp_path / "config.txt"
    config_file.write_text(config_content, encoding="utf-8")
    
    with pytest.raises(ConfigParserError) as excinfo:
        parse_config_file(config_file)
    assert "Sintaxe invalida" in str(excinfo.value)

def test_empty_config(tmp_path):
    config_file = tmp_path / "config.txt"
    config_file.write_text("# Apenas comentarios\n\n  ", encoding="utf-8")
    
    with pytest.raises(ConfigParserError) as excinfo:
        parse_config_file(config_file)
    assert "Nenhum arquivo PDF ou intervalo" in str(excinfo.value)
