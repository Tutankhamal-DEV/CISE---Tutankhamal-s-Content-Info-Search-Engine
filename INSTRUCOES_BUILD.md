# Instruções para Criar o Instalador Standalone (Windows)

Este guia explica como gerar o instalador `.exe` final para o **Tutankhamal Search Engine**, pronto para ser distribuído para usuários finais que não possuem Python instalado.

## Pré-requisitos (Apenas para você, desenvolvedor)

Para compilar o projeto, você precisa ter instalado na sua máquina:

1.  **Python 3.10+** (com opção "Add Python to PATH" marcada).
2.  **Inno Setup 6+** (Ferramenta gratuita para criar instaladores Windows).
    *   Download: [https://jrsoftware.org/isdl.php](https://jrsoftware.org/isdl.php)

---

## Passo a Passo (Automático)

Criei um script que faz todo o processo automaticamente.

1.  Abra a pasta do projeto.
2.  Dê um duplo clique no arquivo **`build_release.bat`**.

O script irá:
1.  Verificar se o Python está instalado.
2.  Instalar as dependências necessárias (`requirements.txt` e `pyinstaller`).
3.  Limpar builds antigos.
4.  Gerar o executável único (`dist\TutankhamalSearchEngine.exe`) usando PyInstaller.
5.  Compilar o instalador final (`dist\Setup\TutankhamalSearchEngine_Installer_v1.0.0.exe`) usando Inno Setup.

---

## Onde está o arquivo final?

Após o sucesso do script, o arquivo para enviar ao cliente estará em:

📂 **`dist\Setup\TutankhamalSearchEngine_Installer_v1.0.0.exe`**

Este é o único arquivo que o usuário final precisa. Ele contém tudo (Python, bibliotecas, imagens) embutido.

---

## Solução de Problemas

### "O script diz que o Inno Setup não foi encontrado"
Se o script não encontrar o `ISCC.exe` automaticamente:
1.  Instale o Inno Setup.
2.  Abra o Inno Setup Compiler manualmente.
3.  Abra o arquivo `installer.iss` que está na raiz do projeto.
4.  Clique no botão **Compile** (ou pressione `Ctrl+F9`).
5.  O instalador será gerado na pasta `dist\Setup`.

### "O usuário diz que a pasta output não apareceu"
O programa foi configurado para criar a pasta `output` automaticamente ao lado do executável instalado (geralmente em `%LocalAppData%\TutankhamalSearchEngine`). O instalador já cuida das permissões para isso.

### "O antivírus bloqueou o instalador"
Como o executável não é assinado digitalmente (o que custa caro), o Windows SmartScreen pode exibir um aviso "Windows protegeu o computador".
*   Instrua o usuário a clicar em **"Mais informações"** -> **"Executar assim mesmo"**.
