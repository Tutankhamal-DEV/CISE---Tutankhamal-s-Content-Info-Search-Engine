# CISE - Build & Distribution Instructions / Instruções de Build e Distribuição

This guide explains how to generate the final standalone installer for **CISE (Content Info Search Engine)**, ready to be distributed to end-users on Windows.

Este guia explica como gerar o instalador standalone final para o **CISE (Content Info Search Engine)**, pronto para ser distribuído para usuários finais no Windows.

---

## 💻 OS Compatibility
- **Windows (.exe)**: Fully compatible with Windows 10 and 11.
- **Source Code**: Cross-platform compatibility (Windows, macOS, Linux) when running via Python.

---

## English Version

### Prerequisites (For Developers)
To compile the project, you must have:
1.  **Python 3.10+** (Windows, macOS, or Linux).
2.  **Inno Setup 6+** (Only for creating the Windows installer).
    *   Download: [https://jrsoftware.org/isdl.php](https://jrsoftware.org/isdl.php)

### Build Process (Automatic)
We provide a script to automate the entire process:
1.  Navigate to the project root folder.
2.  Double-click the **`build_release.bat`** file.

**The script will:**
1.  Verify Python installation.
2.  Install required dependencies (`requirements.txt` and `pyinstaller`).
3.  Clean up previous builds.
4.  Generate the single executable (`dist\TutankhamalSearchEngine.exe`) using PyInstaller.
5.  Compile the final installer (`dist\Setup\CISE_Installer_v1.0.0.exe`) using Inno Setup.

### Final Output
After successful execution, the distribution file will be located at:
`dist\Setup\CISE_Installer_v1.0.0.exe`

---

## 💻 Compatibilidade
- **Windows (.exe)**: Totalmente compatível com Windows 10 e 11.
- **Código Fonte**: Compatibilidade multiplataforma (Windows, macOS, Linux) ao executar via Python.

---

## 🇧🇷 Versão em Português

### Pré-requisitos (Para Desenvolvedores)
Para compilar o projeto, você deve ter:
1.  **Python 3.10+** (Windows, macOS ou Linux).
2.  **Inno Setup 6+** (Somente para criar o instalador Windows).
    *   Download: [https://jrsoftware.org/isdl.php](https://jrsoftware.org/isdl.php)

### Processo de Build (Automático)
Fornecemos um script para automatizar todo o processo:
1.  Abra a pasta raiz do projeto.
2.  Dê um duplo clique no arquivo **`build_release.bat`**.

**O script irá:**
1.  Verificar a instalação do Python.
2.  Instalar as dependências necessárias (`requirements.txt` e `pyinstaller`).
3.  Limpar builds anteriores.
4.  Gerar o executável único (`dist\TutankhamalSearchEngine.exe`) usando PyInstaller.
5.  Compilar o instalador final (`dist\Setup\CISE_Installer_v1.0.0.exe`) usando Inno Setup.

### Arquivo Final
Após a execução bem-sucedida, o arquivo de distribuição estará localizado em:
`dist\Setup\CISE_Installer_v1.0.0.exe`

---

## Legal & Attribution / Licença e Atribuição
Remember that this software is licensed under a **Modified MIT License**. Any distribution must include a link to the original repository.

Lembre-se que este software está licenciado sob uma **Licença MIT Modificada**. Qualquer distribuição deve incluir um link para o repositório original.

Developed by **Tutankhamal DEV**
