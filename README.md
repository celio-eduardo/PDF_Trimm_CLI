# PDF Splitter CLI

Ferramenta de linha de comando (CLI) desenvolvida em Python para fatiar/dividir arquivos PDF em intervalos de paginas baseando-se em um arquivo de configuracao `.txt`.

## 1. Requisitos e Instalacao

A ferramenta necessita do Python 3.8+ e da biblioteca `pypdf` instalada.

Para instalar as dependencias, execute o seguinte comando no terminal (PowerShell, Command Prompt ou Terminal Unix):

```bash
pip install pypdf
```

## 2. Como Executar o Comando via CLI

O script principal e o `main.py`. Ele aceita como argumento o caminho para o arquivo de configuracao `.txt` ou o caminho direto para um arquivo `.pdf`.

### A. Fatiamento via Arquivo de Configuracao
Se voce passar um arquivo `.txt` (ou nao passar nenhum argumento, o que faz buscar o `config.txt` padrao), a ferramenta executara em lote de acordo com as configuracoes.

**Windows (PowerShell / CMD):**
```powershell
python main.py caminho/para/configuracao.txt
```

**Linux / macOS (Shell):**
```bash
python main.py caminho/para/configuracao.txt
```

> [!NOTE]
> Se o arquivo de configuracao estiver no mesmo diretorio de execucao e se chamar `config.txt`, voce pode executar apenas:
> ```bash
> python main.py
> ```

### B. Modo Interativo (Dinamico)
Se voce passar um arquivo com a extensao `.pdf` diretamente, a ferramenta iniciara no **Modo Interativo** diretamente no terminal, permitindo que voce insira os intervalos e os nomes dos arquivos a serem criados em tempo de execucao, sem precisar editar arquivos de configuracao.

**Como Executar:**
```bash
python main.py caminho/para/seu_arquivo.pdf
```

**Exemplo de uso no terminal:**
```text
--- Modo Interativo ---
Arquivo: seu_arquivo.pdf
Total de paginas: 50
A saida sera salva na pasta: caminho/para/seu_arquivo
Digite o intervalo e o nome (ex: '424-424 = Nome Tal' ou '424 = Nome Tal')
Digite 'sair' para encerrar.
------------------------------
Adicionar intervalo > 1-5 = Introducao
Intervalo processado com sucesso!
Adicionar intervalo > 6 = Capitulo 1
Intervalo processado com sucesso!
Adicionar intervalo > sair
Encerrando modo interativo.
```


## 3. Como Estruturar o Arquivo de Configuracao (.txt)

O arquivo de configuracao permite definir multiplos PDFs em um unico local. Cada bloco comeca com o nome ou caminho do arquivo PDF entre colchetes `[...]`, seguido pelas instrucoes de fatiamento.

Consulte o arquivo [config_template.txt](./config_template.txt) para um modelo pratico.

### Regras de Sintaxe:
- **Cabecalho do arquivo:** O nome do arquivo PDF deve possuir a extensao `.pdf` (ex: `[Documento.pdf]`).
- **Intervalo de paginas:** Deve ser no formato `inicio-fim = Nome do arquivo de saida` ou `pagina_unica = Nome do arquivo de saida`.
  - Exemplo: `01-05 = Introducao` extrai as paginas 1 ate 5 (inclusive) e salva como `01-05 - Introducao.pdf`.
  - Exemplo de pagina unica: `05 = Pagina Isolada` extrai apenas a pagina 5 e salva como `05-05 - Pagina Isolada.pdf`.
- **Arquivos de pagina unica (PDFs de 1 pagina):** Se o PDF original possuir apenas 1 pagina, qualquer intervalo solicitado (como `424-424` ou `1-1`) mapeara automaticamente para a unica pagina existente (indice 0), salvando com a numeracao que voce indicar no intervalo. Isso evita erros de indices e arquivos vazios para capitulos de uma unica pagina.
- **Ignorar Linhas e Comentarios:** Linhas em branco e linhas iniciadas com `#` sao ignoradas. Comentarios no final de linhas tambem sao ignorados (ex: `01-05 = Introducao # nota`).
- **Resolução de Caminhos:** Se o caminho do PDF for relativo, o programa tentara localiza-lo primeiramente na mesma pasta do arquivo de configuracao e, em seguida, no diretorio atual de execucao.
- **Pasta de Saida:** Para cada PDF processado, o script cria uma subpasta com o mesmo nome do arquivo original (sem a extensao `.pdf`) **no mesmo diretorio de origem do PDF**. Isso garante que, independentemente de onde o script seja executado, os arquivos fatiados sempre serao salvos na mesma pasta onde esta o livro/PDF original.


## 4. Estrutura do Projeto

O projeto segue principios pragmaticos de Clean Architecture:

- [main.py](./main.py): Ponto de entrada do script.
- [src/cli.py](./src/cli.py): Gerencia os argumentos de linha de comando.
- [src/config_parser.py](./src/config_parser.py): Leitura, parseamento e validacao das regras de configuracao.
- [src/pdf_processor.py](./src/pdf_processor.py): Processamento lazy e fatiamento dos PDFs.
- [src/utils/logger.py](./src/utils/logger.py): Configura gravacao de erros em `error.log` e exibe progresso no terminal.

## 5. Como Executar os Testes

A suite de testes utiliza o framework `pytest`. Para executar todos os testes automatizados, use o comando:

```bash
pytest
```
