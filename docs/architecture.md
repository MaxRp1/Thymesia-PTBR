# Arquitetura da localização

`build.py → discovery → pak → localization → pak.verify → output`

1. **Entrada**. O argumento `--game` precede `THYMESIA_DIR`, pasta atual e bibliotecas registradas da Steam no Windows. O arquivo principal é aberto somente para leitura. O leitor especializado suporta os caminhos não comprimidos usados por esta edição.
2. **Catálogos**. O módulo `src/localization.py` confere os SHA-256 dos recursos de referência. A junção usa namespace, chave e hash de origem. A ordem de chaves é nativa. O índice de texto segue o catálogo inglês e acrescenta doze posições distintas para chaves suplementares. As referências compartilhadas preservam uma única string.
3. **Entrada privada**. Um vetor JSON UTF-8 por posição, por exemplo `["Exemplo {x}", "Valor 25%"]` em uma coleção fictícia. Não reordene o modelo e não use a saída de uma edição diferente. Os arquivos numéricos do fluxo editorial anterior foram consolidados fora do repositório. O formato público aceita as strings finais, sem abreviações editoriais.
4. **Qualidade**. O validador compara tokens, números e formatação, rejeita Unicode inválido, verifica referências e cruza chaves de tabelas. A leitura cmap cobre as fontes examinadas com o algoritmo do construtor original. Cortes visuais exigem inspeção manual.
5. **Saída**. A escrita usa strings UTF-16LE e índices do pacote local. Um segundo percurso compara cada payload reconstruído. `--reference` exige a impressão digital em `tests/reference.json` antes de gravar o resultado. Não desative os asserts com `-O`.

## Regressão

Os testes usam diretórios e arquivos binários sintéticos, corrompem offsets e dados e verificam aliases, acentos e tags. A integração com a entrada privada do mantenedor reproduziu byte por byte o PAK de 277.025 bytes da campanha. A validação de menus, legibilidade e contexto pertence ao teste manual. Não publique o modelo local, mesmo sem alterações.
