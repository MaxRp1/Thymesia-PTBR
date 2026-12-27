# Como contribuir

1. Abra uma issue com a tela afetada e o resultado esperado. Para texto, use um exemplo inventado com a mesma estrutura. Evite spoilers.
2. Crie um branch pequeno. Separe alterações do leitor, do formato e das validações. Não inclua textos do jogo ou a tradução da campanha.
3. Execute `python -m unittest discover -s tests -v` e `python build.py --help` com Python 3.11+. Inclua um caso de regressão sintético para cada correção.
4. Se tiver entradas autorizadas, faça o teste local descrito no README. Informe ambiente, resultado e se o resultado chegou a ser testado em jogo.
5. Revise `git diff --cached`. Nunca anexe catálogos, PAKs, saves, logs brutos, identificadores, tokens ou caminhos pessoais.

Descreva a motivação e como reproduzir o problema. Informe o uso de IA e a revisão humana. Enquanto a licença estiver pendente, discuta os termos com o mantenedor antes de enviar código. Compartilhe apenas trabalho que tenha direito de disponibilizar.
