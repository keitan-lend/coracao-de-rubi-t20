# 💎 Coração de Rubi — Uma Jornada Heroica em Arton

*Sua próxima grande aventura começa aqui!*

Prepare os dados, reúna seus aventureiros e afie suas armas: uma grande jornada espera por você!

**Coração de Rubi** é uma das grandes Jornadas Heroicas de Tormenta20. Uma aventura que começa com sonhos de reconhecimento e heroísmo, mas que pode levar os personagens a enfrentar ameaças muito maiores do que imaginavam.

Este módulo foi criado para ajudar Mestres a trazer essa campanha para dentro do **Foundry Virtual Tabletop**, reunindo recursos preparados para facilitar a organização e a condução das aventuras.

Menos trabalho preparando materiais. Mais tempo para contar histórias, interpretar personagens e colocar os aventureiros em situações perigosamente interessantes!

---

## 🗺️ O que você encontrará nesta jornada?

O módulo reúne materiais de apoio para utilizar a campanha no Foundry VTT.

### 📖 As aventuras

Um compêndio dedicado às seis aventuras da campanha, organizado para facilitar a utilização do material durante as sessões.

### 🧙 Fichas e personagens

Recursos de personagens e criaturas preparados para utilização no ambiente virtual, ajudando o Mestre a organizar os encontros e povoar suas aventuras.

### 🏞️ Mapas e cenas

Mapas preparados para transportar sua mesa aos diferentes cenários da campanha, facilitando a ambientação e a condução dos encontros.

### 📜 Handouts e documentos

Materiais de apoio para apresentar informações, pistas e outros elementos da aventura aos jogadores.

### ⚔️ Itens e parceiros

Um segundo compêndio reúne itens e parceiros relacionados ao conteúdo da campanha, deixando esses recursos organizados e disponíveis no Foundry.

---

## 🎒 O que acompanha o módulo?

| Compêndio                              | Conteúdo                                                    |
| -------------------------------------- | ----------------------------------------------------------- |
| 📖 Coração de Rubi - Aventuras         | Material organizado para as seis aventuras da campanha.     |
| ⚔️ Coração de Rubi - Itens e Parceiros | Itens e parceiros disponibilizados em um compêndio próprio. |

Os materiais são organizados em compêndios para facilitar a importação e utilização no seu mundo.

---

## ⚠️ Antes de partir para a aventura...

Há algumas coisas importantes que você precisa saber antes de começar.

**Este módulo NÃO contém a história da campanha.**

Ele disponibiliza recursos preparados para o Foundry VTT, mas não substitui o livro oficial de Coração de Rubi.

Para conduzir a campanha, você precisará adquirir e consultar o material original. Sem ele, os recursos disponibilizados aqui não serão suficientes para acompanhar a história e conduzir todas as aventuras.

Também não estão incluídos suplementos ou materiais adicionais que não façam parte do escopo deste projeto.

### 📚 Materiais necessários

- Foundry Virtual Tabletop **V14**.
- Sistema **Tormenta20 versão 1.6.7** para Foundry VTT.
- Livro oficial da Jornada Heroica **Coração de Rubi**.
- Livro Básico de Tormenta20, conforme necessário para utilizar as regras da campanha.

---

## ⚙️ Como instalar

A instalação é simples e pode ser feita diretamente pelo Foundry VTT.

### 🚀 Opção 1 — Instalação pelo manifesto (recomendada)

1. Abra o Foundry VTT.

2. Acesse a seção **Módulos Complementares (Add-on Modules)**.

3. Clique em **Instalar Módulo (Install Module)**.

4. Localize o campo **Manifest URL**.

5. Cole o endereço abaixo:

   ```text
   https://github.com/keitan-lend/coracao-de-rubi-t20/releases/latest/download/module.json
   ```

6. Clique em **Instalar (Install)** e aguarde a conclusão.

Pronto! O módulo estará disponível para utilização nos seus mundos.

### 📦 Opção 2 — Instalação manual

Se preferir instalar manualmente:

1. Acesse a página de [Releases do projeto](https://github.com/keitan-lend/coracao-de-rubi-t20/releases).

2. Baixe o arquivo `module.zip` da versão desejada.

3. Extraia o conteúdo na pasta:

   ```text
   Data/modules/coracao-de-rubi-t20/
   ```

4. Verifique se o arquivo `module.json` está diretamente dentro dessa pasta.

5. Reinicie o Foundry VTT, caso necessário.

---

## 🎲 Como utilizar

Depois de instalar o módulo:

1. Abra o mundo em que deseja utilizar a campanha.
2. Acesse **Configurações → Gerenciar Módulos**.
3. Localize **Coração de Rubi - Tormenta20**.
4. Ative o módulo e salve as configurações.
5. Abra a seção de **Compêndios**.

Você encontrará os seguintes compêndios:

- **Coração de Rubi - Aventuras:** acesse e importe as aventuras para o seu mundo.
- **Coração de Rubi - Itens e Parceiros:** consulte e importe os recursos adicionais conforme a necessidade da sua campanha.

Lembre-se: importe somente o que precisar e organize os materiais de acordo com a preparação das suas sessões.

---

## ❤️ Sobre o projeto

Este é um projeto independente, desenvolvido por fãs e para fãs, com o objetivo de facilitar a utilização de Coração de Rubi no Foundry VTT.

A ideia é ajudar outros Mestres a aproveitarem melhor suas campanhas, reduzindo o trabalho de preparação manual e tornando a experiência de jogar Tormenta20 no ambiente virtual ainda mais agradável.

Encontrou algum problema ou tem alguma sugestão? Contribuições e comentários são bem-vindos!

---

## ⚖️ Avisos legais

Este é um projeto de fã, independente, sem fins lucrativos e **sem qualquer vínculo ou afiliação com a Jambô Editora**.

**Tormenta20 e Coração de Rubi são propriedades de seus respectivos detentores de direitos autorais, incluindo a Jambô Editora.**

Este módulo não tem a intenção de substituir, reproduzir ou distribuir o livro oficial da campanha. Seu propósito é disponibilizar recursos de apoio para utilização no Foundry VTT.

**Caso solicitado pela editora, este módulo será retirado do ar imediatamente.**

Respeite os direitos autorais e adquira os materiais oficiais para aproveitar a campanha.

---

## 🛠️ Informações para desenvolvedores

\<details> \<summary>Instruções de geração e publicação do módulo\</summary>

### Requisitos para desenvolvimento

- Python com Pillow, NumPy, OpenCV e pdfplumber.
- Node.js.
- Poppler.
- Arquivos PDF necessários para geração dos recursos.
- Código-fonte do sistema Tormenta20.

### Geração dos materiais

```bash
python scripts/dev/build_aventura02.py <livro-da-campanha.pdf> <livro-basico.pdf>

python scripts/dev/build.py <livro-da-campanha.pdf> <livro-basico.pdf> <pasta-do-sistema>

python scripts/build-packs.py && python scripts/check-assets.py
```

Ajuste `SYS` em `scripts/dev/statblock-harness/env.mjs` para indicar a pasta do sistema Tormenta20.

### Publicação

Para publicar uma nova versão, crie uma tag correspondente à versão desejada:

```bash
git tag vX.Y.Z
git push origin vX.Y.Z
```

Consulte as configurações de publicação do repositório para os procedimentos de release.

\</details>

---

**Que os deuses favoreçam seus aventureiros. E que a Tormenta não encontre seu caminho até eles... pelo menos não antes da hora!** 💎
