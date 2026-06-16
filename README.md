# PDF Splitter CLI

Ferramenta de linha de comando (CLI) desenvolvida em Python para fatiar/dividir arquivos PDF em intervalos de paginas baseando-se em um arquivo de configuracao `.txt`.

## 1. Requisitos e Instalacao

A ferramenta necessita do Python 3.8+ e da biblioteca `pypdf` instalada.

Para instalar as dependencias, execute o seguinte comando no terminal (PowerShell, Command Prompt ou Terminal Unix):

```bash
pip install pypdf
```

## 2. Como Executar o Comando via CLI

O script principal e o `main.py`. Ele aceita como argumento o caminho para o arquivo de configuracao `.txt`. Caso nenhum argumento seja fornecido, o programa busca por um arquivo chamado `config.txt` no diretorio atual.

### Windows (PowerShell / CMD):
```powershell
python main.py caminho/para/configuracao.txt
```

### Linux / macOS (Shell):
```bash
python main.py caminho/para/configuracao.txt
```

> [!NOTE]
> Se o arquivo de configuracao estiver no mesmo diretorio de execucao e se chamar `config.txt`, voce pode executar apenas:
> ```bash
> python main.py
> ```

## 3. Como Estruturar o Arquivo de Configuracao (.txt)

O arquivo de configuracao permite definir multiplos PDFs em um unico local. Cada bloco comeca com o nome ou caminho do arquivo PDF entre colchetes `[...]`, seguido pelas instrucoes de fatiamento.

Consulte o arquivo [config_template.txt](file:///C:/Users/Eduardo/Documents/GitHub/PDF_Trimm_CLI/config_template.txt) para um modelo pratico.

### Regras de Sintaxe:
- **Cabecalho do arquivo:** O nome do arquivo PDF deve possuir a extensao `.pdf` (ex: `[Documento.pdf]`).
- **Intervalo de paginas:** Deve ser no formato `inicio-fim = Nome do arquivo de saida` ou `pagina_unica = Nome do arquivo de saida`.
  - Exemplo: `01-05 = Introducao` extrai as paginas 1 ate 5 (inclusive) e salva como `01-05 - Introducao.pdf`.
  - Exemplo de pagina unica: `05 = Pagina Isolada` extrai apenas a pagina 5 e salva como `05-05 - Pagina Isolada.pdf`.
- **Ignorar Linhas e Comentarios:** Linhas em branco e linhas iniciadas com `#` sao ignoradas. Comentarios no final de linhas tambem sao ignorados (ex: `01-05 = Introducao # nota`).
- **Resolução de Caminhos:** Se o caminho do PDF for relativo, o programa tentara localiza-lo primeiramente na mesma pasta do arquivo de configuracao e, em seguida, no diretorio atual de execucao.

## 4. Estrutura do Projeto

O projeto segue principios pragmaticos de Clean Architecture:

- [main.py](file:///C:/Users/Eduardo/Documents/GitHub/PDF_Trimm_CLI/main.py): Ponto de entrada do script.
- [src/cli.py](file:///C:/Users/Eduardo/Documents/GitHub/PDF_Trimm_CLI/src/cli.py): Gerencia os argumentos de linha de comando.
- [src/config_parser.py](file:///C:/Users/Eduardo/Documents/GitHub/PDF_Trimm_CLI/src/config_parser.py): Leitura, parseamento e validacao das regras de configuracao.
- [src/pdf_processor.py](file:///C:/Users/Eduardo/Documents/GitHub/PDF_Trimm_CLI/src/pdf_processor.py): Processamento lazy e fatiamento dos PDFs.
- [src/utils/logger.py](file:///C:/Users/Eduardo/Documents/GitHub/PDF_Trimm_CLI/src/utils/logger.py): Configura gravacao de erros em `error.log` e exibe progresso no terminal.

## 5. Como Executar os Testes

A suite de testes utiliza o framework `pytest`. Para executar todos os testes automatizados, use o comando:

```bash
pytest
```
