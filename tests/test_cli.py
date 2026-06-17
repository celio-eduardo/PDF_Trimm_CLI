import sys
from pathlib import Path
import pytest
from unittest.mock import patch, MagicMock
import pypdf
from src.cli import main_cli, run_interactive_mode

def create_dummy_pdf(path: Path, num_pages: int = 5):
    """Auxiliar para gerar um PDF valido com N paginas em branco."""
    writer = pypdf.PdfWriter()
    for _ in range(num_pages):
        writer.add_blank_page(width=100, height=100)
    with open(path, "wb") as f:
        writer.write(f)

def test_run_interactive_mode_quit(tmp_path):
    pdf_path = tmp_path / "documento.pdf"
    create_dummy_pdf(pdf_path, num_pages=5)
    
    # Simula o usuario digitando "sair" imediatamente
    with patch("builtins.input", return_value="sair") as mock_input, \
         patch("builtins.print") as mock_print:
        run_interactive_mode(pdf_path)
        
        mock_input.assert_called_once()
        # Verifica se imprimiu a mensagem de encerramento
        any_quit_msg = any("Encerrando modo interativo" in call[0][0] for call in mock_print.call_args_list if call[0])
        assert any_quit_msg

def test_run_interactive_mode_valid_and_quit(tmp_path):
    pdf_path = tmp_path / "documento.pdf"
    create_dummy_pdf(pdf_path, num_pages=5)
    
    # Simula o usuario digitando um intervalo valido e depois "sair"
    inputs = ["2-3 = Capitulo 2", "sair"]
    with patch("builtins.input", side_effect=inputs) as mock_input, \
         patch("builtins.print") as mock_print:
        run_interactive_mode(pdf_path)
        
        assert mock_input.call_count == 2
        
        # Verifica se a pasta de saida foi criada e o arquivo foi fatiado
        output_dir = tmp_path / "documento"
        assert output_dir.exists()
        file = output_dir / "2-3 - Capitulo 2.pdf"
        assert file.exists()
        
        reader = pypdf.PdfReader(file)
        assert len(reader.pages) == 2

def test_run_interactive_mode_invalid_format(tmp_path):
    pdf_path = tmp_path / "documento.pdf"
    create_dummy_pdf(pdf_path, num_pages=5)
    
    # Simula o usuario digitando um formato invalido, depois um intervalo valido e depois sair
    inputs = ["formato_invalido", "1 = Introducao", "sair"]
    with patch("builtins.input", side_effect=inputs) as mock_input, \
         patch("builtins.print") as mock_print:
        run_interactive_mode(pdf_path)
        
        assert mock_input.call_count == 3
        
        output_dir = tmp_path / "documento"
        file = output_dir / "1-1 - Introducao.pdf"
        assert file.exists()

def test_main_cli_with_pdf(tmp_path):
    pdf_path = tmp_path / "documento.pdf"
    create_dummy_pdf(pdf_path, num_pages=2)
    
    # Mock para sys.argv simulando passar o PDF como argumento
    # E mock de run_interactive_mode para nao rodar o loop infinito do input
    with patch("sys.argv", ["main.py", str(pdf_path)]), \
         patch("src.cli.run_interactive_mode") as mock_interactive, \
         pytest.raises(SystemExit) as sys_exit:
        main_cli()
        
    assert sys_exit.value.code == 0
    mock_interactive.assert_called_once_with(Path(pdf_path))
