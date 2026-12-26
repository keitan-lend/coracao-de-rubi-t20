# Coração de Rubi - Tormenta20 (Foundry v14)

> [!IMPORTANT]
> **Projeto de fã, sem fins lucrativos e sem vínculo com a editora.**
> Tormenta 20 é propriedade da [Jambô Editora](https://jamboeditora.com.br/).
> Este módulo não substitui o livro.
>
> **Caso solicitado pela editora esse módulo será tirado do ar imediatamente!**

Fichas, mapas, handouts e itens da Jornada Heroica **Coração de Rubi**. Não traz a história: é preciso ter o livro.
Requer Foundry v14 e Tormenta20 1.6.7.

## Situação (0.3.0)
As seis aventuras. Depois de ativar o módulo, importe cada uma pelo compêndio "Coração de Rubi - Aventuras".

## Instalar pelo manifesto
No Foundry: Módulos > Instalar Módulo > cole em "Manifest URL":

    https://github.com/keitan-lend/coracao-de-rubi-t20/releases/latest/download/module.json

## Instalar manualmente
Extraia `module.zip` em `Data/modules/coracao-de-rubi-t20/` e reinicie o Foundry.

## Regerar
    python scripts/dev/build_aventura02.py <livro-da-campanha.pdf> <livro-basico.pdf>
    python scripts/dev/build.py <livro-da-campanha.pdf> <livro-basico.pdf> <pasta-do-sistema>
    python scripts/build-packs.py && python scripts/check-assets.py
Ajuste `SYS` em `scripts/dev/statblock-harness/env.mjs` para a pasta do sistema. Precisa de Python (pillow, numpy, opencv, pdfplumber), Node e poppler.

## Publicar uma versão
    git tag v0.2.0
    git push origin v0.2.0
