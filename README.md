# Árvore da vida

Guia interativo, em português, de toda a vida da Terra. Começa na biosfera e desce, nível a nível, por domínios, reinos, filos, classes, ordens e famílias até as espécies e tipos de seres vivos.

- **580 grupos e 1.225 espécies e tipos**: animais, plantas, fungos, protistas, bactérias, arqueias, dinossauros e outros extintos, e os vírus à parte.
- Cada grupo tem nome popular, nome científico, uma descrição curta e uma silhueta.
- Busca por nome popular ou científico, sem precisar de acentos.
- Cada tela tem seu próprio endereço (por exemplo `#crocodilos`), então dá para mandar o link de um grupo.

A classificação é simplificada para consulta. Alguns agrupamentos tradicionais, como peixes, répteis, lagartos e protistas, não correspondem a um único ramo evolutivo.

## Publicar no GitHub Pages

O site é estático: só `index.html` e `silhuetas.png`, na raiz do repositório.

1. No repositório, abra **Settings → Pages**.
2. Em **Build and deployment**, escolha **Deploy from a branch**, branch `main`, pasta `/ (root)`, e salve.
3. Em um ou dois minutos o site aparece em `https://SEU-USUARIO.github.io/NOME-DO-REPOSITORIO/`.

Abrir o `index.html` direto do disco pode não mostrar as silhuetas, porque o navegador bloqueia esse tipo de imagem em arquivos locais. Para testar no computador, rode `python -m http.server` na pasta e abra `http://localhost:8000`.

## Como editar

Os grupos ficam em [`src/dados.txt`](src/dados.txt), um por linha. A hierarquia vem da indentação: cada espaço a mais no começo da linha é um nível abaixo.

```
<nível> Nome popular | Nome científico | Descrição | desenho
```

- **Nível:** `d` domínio, `r` reino, `f` filo, `c` classe, `o` ordem, `a` família, `x` grupo informal, `e` espécie ou tipo.
- **Descrição** e **desenho** são opcionais. As espécies (`e`) normalmente têm só nome popular e científico.
- O **desenho** é o nome de um ícone de `src/icones.js`, usado quando o grupo não tem silhueta; sem ele, o grupo herda o do grupo acima.

Exemplo:

```
      a Crocodilos | Crocodylidae | Focinho mais fino e dentes à mostra com a boca fechada. | croc
       e Crocodilo-do-nilo | Crocodylus niloticus
```

Depois de editar, remonte a página:

```
cd src
pip install pillow
python montar.py
```

O script junta os dados, busca no PhyloPic as silhuetas dos grupos novos (só imagens de licença livre) e gera de novo `index.html`, `silhuetas.png` e `CREDITOS.md`. Para remontar sem acessar a internet, use `python montar.py --sem-busca`.

Para forçar a silhueta de um grupo, acrescente-o ao dicionário `OVR` em `src/montar.py`, com o nome científico de uma espécie ou gênero que o represente bem.

## Arquivos

| Arquivo | O que é |
|---|---|
| `index.html` | A página pronta (gerada pelo script) |
| `silhuetas.png` | Todas as silhuetas reunidas numa imagem só (gerada) |
| `CREDITOS.md` | Autor e licença de cada silhueta (gerado) |
| `src/dados.txt` | Grupos, nomes e descrições |
| `src/modelo.html` | Molde da página: layout, estilo e código da navegação |
| `src/icones.js` | Desenhos próprios para os grupos sem silhueta |
| `src/montar.py` | Script que monta tudo |
| `src/cache.json` | Respostas já obtidas do PhyloPic, para não consultar de novo |

## Créditos

As silhuetas são do [PhyloPic](https://www.phylopic.org), com autor e licença listados em [CREDITOS.md](CREDITOS.md) e indicados na própria página, abaixo da imagem de cada grupo. Imagens CC BY-SA continuam sob a mesma licença.
