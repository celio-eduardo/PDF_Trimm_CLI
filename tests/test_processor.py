import pytest
from pathlib import Path
import pypdf
from src.pdf_processor import split_pdf, PDFProcessorError
from src.utils.logger import logger

def create_dummy_pdf(path: Path, num_pages: int = 5):
    """Auxiliar para gerar um PDF valido com N paginas em branco."""
    writer = pypdf.PdfWriter()
    for _ in range(num_pages):
        writer.add_blank_page(width=100, height=100)
    with open(path, "wb") as f:
        writer.write(f)

def test_split_pdf_success(tmp_path):
    pdf_path = tmp_path / "documento.pdf"
    create_dummy_pdf(pdf_path, num_pages=5)
    
    intervals = [
        {"start": 1, "end": 3, "name": "Introducao"},
        {"start": 3, "end": 5, "name": "Desenvolvimento com * / caracteres invalidos"},
        {"start": 5, "end": 5, "name": "Fim"}
    ]
    
    split_pdf(pdf_path, intervals, logger)
    
    output_dir = tmp_path / "documento"
    assert output_dir.exists()
    assert output_dir.is_dir()
    
    file1 = output_dir / "1-3 - Introducao.pdf"
    file2 = output_dir / "3-5 - Desenvolvimento com   caracteres invalidos.pdf"
    file3 = output_dir / "5-5 - Fim.pdf"
    
    assert file1.exists()
    assert file2.exists()
    assert file3.exists()
    
    # Verifica a quantidade de paginas
    reader1 = pypdf.PdfReader(file1)
    assert len(reader1.pages) == 3
    
    reader2 = pypdf.PdfReader(file2)
    assert len(reader2.pages) == 3
    
    reader3 = pypdf.PdfReader(file3)
    assert len(reader3.pages) == 1

def test_split_pdf_out_of_bounds(tmp_path):
    pdf_path = tmp_path / "documento.pdf"
    create_dummy_pdf(pdf_path, num_pages=3)
    
    intervals = [
        {"start": 1, "end": 5, "name": "Ajustado"},
        {"start": 4, "end": 6, "name": "Ignorado"}
    ]
    
    split_pdf(pdf_path, intervals, logger)
    
    output_dir = tmp_path / "documento"
    file_adjusted = output_dir / "1-3 - Ajustado.pdf"
    
    assert file_adjusted.exists()
    
    # Verifica que apenas um arquivo foi criado
    created_files = list(output_dir.glob("*.pdf"))
    assert len(created_files) == 1
    assert created_files[0].name == "1-3 - Ajustado.pdf"

def test_split_corrupted_pdf(tmp_path):
    pdf_path = tmp_path / "corrompido.pdf"
    pdf_path.write_bytes(b"Este nao e um arquivo PDF valido!")
    
    intervals = [{"start": 1, "end": 2, "name": "Falha"}]
    
    with pytest.raises(PDFProcessorError) as excinfo:
        split_pdf(pdf_path, intervals, logger)
    assert "corrompido ou e invalido" in str(excinfo.value)

def test_split_missing_pdf():
    pdf_path = Path("pdf_nao_existente.pdf")
    intervals = [{"start": 1, "end": 2, "name": "Falha"}]
    
    with pytest.raises(PDFProcessorError) as excinfo:
        split_pdf(pdf_path, intervals, logger)
    assert "Arquivo PDF nao encontrado" in str(excinfo.value)

def test_split_single_page_pdf_with_higher_interval(tmp_path):
    pdf_path = tmp_path / "documento_1pag.pdf"
    create_dummy_pdf(pdf_path, num_pages=1)
    
    intervals = [
        {"start": 424, "end": 424, "name": "Capitulo Curto"}
    ]
    
    split_pdf(pdf_path, intervals, logger)
    
    output_dir = tmp_path / "documento_1pag"
    assert output_dir.exists()
    
    file1 = output_dir / "424-424 - Capitulo Curto.pdf"
    assert file1.exists()
    
    reader = pypdf.PdfReader(file1)
    assert len(reader.pages) == 1
