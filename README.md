# Thymesia • PT-BR

[English](README.en.md)

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/downloads/) [![Windows](https://img.shields.io/badge/Windows-x64-0078D4)](docs/architecture.md) [![UE](https://img.shields.io/badge/UE-4.27-343434)](docs/architecture.md) [![Testes](https://github.com/MaxRp1/Thymesia-PTBR/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/MaxRp1/Thymesia-PTBR/actions/workflows/test.yml)

Ferramentas em Python para construir e verificar uma localização de **Thymesia em português brasileiro** a partir de uma instalação local. A motivação foi jogar a campanha em português sem perder os ícones de controle, os valores das habilidades ou a formatação dos menus.

> **Este repositório contém o código.** A tradução da campanha, os textos originais e o PAK pronto ficam fora da distribuição. É preciso fornecer uma tradução autorizada ou produzir a sua. O jogo sozinho não gera a tradução.

## Como funciona

O leitor de PAK v11 cruza o catálogo inglês com as chaves nativas. O construtor preserva identificadores e hashes, refaz as referências de strings e verifica o resultado antes de gravar um pacote separado. Na edição estudada foram verificadas **1.604 chaves**, incluindo as 1.585 presentes em inglês, e **21 tabelas** com 1.528 registros. O arquivo privado usa 1.448 posições de texto.

## Construir e instalar

Use Windows x64, uma cópia legítima da edição Steam para PC estudada (Unreal Engine 4.27) e Python 3.11 ou mais recente, sem `-O`. Só a biblioteca padrão é necessária. Execute os comandos no PowerShell na raiz do repositório.

1. Feche o jogo. Para criar uma tradução local, execute `python build.py --template`. Isso gera material original em `build/source.private.json`. Guarde-o em privado.
2. Crie a pasta `private` e faça uma cópia do modelo chamada `private/pt-BR.private.json`. Substitua as strings pelos textos autorizados na mesma ordem. Preserve marcações, números, quebras e a normalização Unicode NFC. Se já tem a tradução compatível, use diretamente esse arquivo.
3. Execute `python build.py --translations private/pt-BR.private.json`. O programa procura bibliotecas da Steam. Para indicar a pasta que contém `PlagueProject`, acrescente `--game "<pasta do jogo>"`. Também é possível definir `THYMESIA_DIR`.
4. Confira o SHA-256 impresso. Use `--reference` apenas com o conjunto exato da campanha. Uma tradução diferente produzirá outro hash.
5. Copie **somente** `build/Thymesia_PTBR_999_P.pak` para `PlagueProject/Content/Paks/` dentro do jogo. Se existir um arquivo homônimo, guarde-o fora da pasta antes. Nenhum comando do construtor instala o mod automaticamente.
6. Abra o jogo pela Steam e selecione **English**. O mod ocupa esse idioma. Confira menus, acentos e ícones. Os demais idiomas permanecem disponíveis.

## Desinstalação e problemas

Com o jogo fechado, retire apenas `Thymesia_PTBR_999_P.pak` de `Paks`. Se havia uma versão anterior, devolva-a. Não remova o pacote original.

- **Versão incompatível** — confira o diretório e a edição do jogo. Não desative as verificações de hash.
- **Erro de índice** — compare a mesma posição do modelo e da tradução, a partir de zero. Procure tokens, números ou quebras alterados.
- **Texto em inglês ou cortado** — confirme o idioma, procure outro mod de localização e teste a opção de ajuste de texto. A verificação de glifos cobre as fontes analisadas. Não mede o espaço disponível em cada tela.

O escopo é o recurso Game.locres da edição validada. Imagens com texto, dublagem e conteúdo fora desse recurso não são substituídos.

## Testes e colaboração

Execute `python -m unittest discover -s tests -v` na raiz. A suíte sintética também roda no fluxo de CI definido no repositório. O teste de integração usa arquivos locais e `--reference`. O autor relata cerca de 20 horas de campanha com os dois mods e todas as conquistas. Esse relato não certifica todas as combinações de hardware ou versões do jogo.

Leia [a arquitetura](docs/architecture.md), [o guia de contribuição](CONTRIBUTING.md), [o histórico](CHANGELOG.md) e [o escopo de distribuição](docs/rights.md). Use exemplos inventados em testes e relatos públicos.

## Créditos

Projeto independente do mantenedor, com assistência do OpenAI Codex na análise, programação, tradução, revisão e documentação. O mantenedor dirigiu o trabalho e testou o jogo. Thymesia é um jogo da OverBorder Studio, publicado pela Team17. Este projeto não é oficial nem endossado pelos titulares. O código próprio segue a [licença MIT](LICENSE).
