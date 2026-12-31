# Como atualizar as imagens

`python3 ferramentas/gerar_svgs.py` escreve tudo em `svg/` (precisa do `fontTools`; lê as fontes de `~/projetos/rafael-marca/site/fontes`).

- O GitHub não roda JavaScript nem CSS no README; mostra SVG com animação CSS dentro. O texto vira desenho para não depender de fonte.
- Títulos de seção têm duas versões (`-claro` e `-escuro`), trocadas pelo `<picture>` conforme o tema de quem abre.
- Quem pediu "reduzir movimento" vê tudo pronto, sem animação.
- Fontes sob licença OFL: Archivo, Plus Jakarta Sans e Inter (licenças nesta pasta).
