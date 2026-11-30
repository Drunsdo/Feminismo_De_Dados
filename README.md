# Trazer à luz

> **Aviso de conteúdo:** este projeto trata de tentativas de suicídio.
> **Se você precisar de ajuda, ligue 188.** O CVV (Centro de Valorização da Vida) atende de graça,
> 24 horas, também por chat e e-mail em [cvv.org.br](https://cvv.org.br).

Trabalho final da disciplina **Feminismo de Dados** (MO810, IC/Unicamp, Profa. Sandra Avila),
baseada no livro *Data Feminism* (D'Ignazio & Klein, 2020). O tema são as notificações de
tentativas de suicídio de mulheres em Campinas (SP), de janeiro de 2017 a outubro de 2026, no
Sisnov: o que os dados mostram, o que deixam de fora e o que dá para fazer.

**Grupo:** Cristina Oliveira Romanin, Letízia Manuella Serqueira Eugênio e Rogério Matheus Gomes Moura

---

## 1. As partes do projeto

O projeto tem cinco partes. Cada uma fica numa pasta, tem o seu README e funciona sozinha:
quem quiser reproduzir ou reaproveitar só uma delas copia só aquela pasta.

| Pasta | O que é | Tecnologia | Para reproduzir |
|---|---|---|---|
| [`visualizacao-girassois/`](visualizacao-girassois/) | Vídeo com sonificação: um girassol para cada 10 notificações, um ano por dia | Python (vídeo e som) | [README](visualizacao-girassois/README.md) |
| [`mapa-campinas/`](mapa-campinas/) | Mapa interativo dos seis distritos de saúde, em tons de amarelo | HTML + D3 + GeoJSON; Python para os polígonos | [README](mapa-campinas/README.md) |
| [`caminho-do-dado/`](caminho-do-dado/) | Tabuleiro: o caminho de uma notificação, do atendimento ao painel, e onde o caso pode se perder | HTML + CSV | [README](caminho-do-dado/README.md) |
| [`girassol-dss/`](girassol-dss/) | Girassol dos determinantes sociais da saúde: o que a ficha registra sobre a vida das mulheres | HTML + CSV | [README](girassol-dss/README.md) |
| [`analises-datasus/`](analises-datasus/) | Comparações com os microdados do DATASUS: internações, óbitos, estado de SP, Brasil e outras cidades | Notebooks Python (Colab) | [README](analises-datasus/README.md) |

O **site** junta as cinco partes numa página com abas, na ordem da apresentação: Início,
A base (de onde vêm os dados, como chegamos a eles, o caminho do dado e o recorte), Luz (o que
os dados mostram: vídeo, mapa, linha do tempo e quem aparece), Sombra (o que os dados não
mostram, quem a ficha quase não enxerga e o girassol dos determinantes), Comparações, Os 7
Princípios (com as recomendações e o bordado), Raízes (o caminho do trabalho, o que deixamos de
lado e quem nos ajudou) e Equipe. A aba Apoio (encaminhamentos, onde as notificações começam e
onde buscar ajuda, com CVV, Mapa da Saúde Mental, serviços da Unicamp e os 15 CAPS de Campinas)
abre pelo botão "Apoio", no topo de todas as páginas.

## 2. Estrutura do repositório

```
trazer-a-luz/
├── index.html               # o site integrado (gerado por montar_site.py; não edite à mão)
├── montar_site.py           # junta as partes no index.html
├── README.md
├── LICENSE
├── site/                    # o que é só do site
│   ├── modelo.html          # textos, estilos e gráficos próprios do site, com marcadores
│   ├── dados_planilha.json  # série mensal e raça/cor por ano (extraídos da planilha)
│   ├── extrair_planilha.py  # refaz o dados_planilha.json a partir da planilha
│   └── d3.v7.min.js         # biblioteca D3, embutida no site para funcionar sem internet
├── midia/
│   ├── girassois_sonificacao.mp4   # cópia comprimida do vídeo (≈10 MB)
│   ├── bordado.jpg          # foto do mapa bordado (abas Os 7 Princípios e Raízes)
│   ├── reuniao_juliana.jpg  # reunião com a Caju Cultura (aba Raízes)
│   ├── prints/              # prints do TabNet, do pedido de acesso e do painel (aba A base)
│   ├── equipe/              # fotos do grupo (aba Equipe)
│   └── processo/            # fotos do processo, no carrossel da aba Equipe
├── visualizacao-girassois/  # parte 1: vídeo e sonificação
├── mapa-campinas/           # parte 2: mapa dos distritos
├── caminho-do-dado/         # parte 3: tabuleiro
├── girassol-dss/            # parte 4: girassol dos determinantes
└── analises-datasus/        # parte 5: notebooks e resultados das comparações com o DATASUS
```

### Como o site usa cada pasta

O `montar_site.py` lê as pastas e escreve o `index.html` da raiz:

| O site pega | De onde |
|---|---|
| Tabuleiro da aba "A base" (página, estilos e textos das casas) | `caminho-do-dado/index.html` e `casas.csv` |
| Girassol dos determinantes da aba "Sombra" (página, estilos e textos das partes) | `girassol-dss/index.html` e `determinantes.csv` |
| Prints da aba "A base" e fotos das abas Raízes, Equipe e Os 7 Princípios | `midia/` |
| Polígonos e números do mapa | `mapa-campinas/dados/` |
| Cartões 7 a 12 da aba "Comparações" | `analises-datasus/resultados/resultados_02.json` e `resultados_03.json` |
| Gráfico mensal e de raça/cor | `site/dados_planilha.json`, extraído de `visualizacao-girassois/dados/Painel_Violencias_Campinas_filtrado.xlsx` |
| Vídeo | `midia/girassois_sonificacao.mp4`; se o arquivo não existir, o site usa o [YouTube](https://www.youtube.com/watch?v=OEnffoy4wes) |
| PDFs citados (boletim, ficha) | ficam nas pastas das partes e o site aponta para lá |

Assim existe uma única cópia de cada conteúdo. Para mudar o texto de uma casa do tabuleiro, por
exemplo, edite `caminho-do-dado/casas.csv` e rode o script de novo: a mudança aparece no
tabuleiro sozinho e no site.

## 3. Como montar o site

Só precisa de Python 3 (sem bibliotecas extras). Na pasta raiz:

```bash
python montar_site.py
```

O resultado é o `index.html`, um arquivo único: abre com dois cliques, sem servidor e sem
internet. Os textos, os gráficos e o D3 vão embutidos, e o vídeo é lido da pasta `midia/`. Sem
internet, só o YouTube e as fontes tipográficas do Google não carregam (o navegador usa uma
fonte parecida).

Se o script avisar que não achou um trecho, a página de uma das partes mudou num ponto que o
site usa (por exemplo, um `id` renomeado). A mensagem diz qual trecho procurar no `montar_site.py`.

Os textos próprios do site (história, comparações, princípios, recomendações) ficam em
`site/modelo.html`. Os números escritos à mão estão no bloco `DATA_CONFIG`, no começo do
script desse arquivo.

## 4. Como publicar

1. Crie um repositório no GitHub e envie todos os arquivos, mantendo as pastas
   (**Add file** > **Upload files**; arraste as pastas inteiras). O GitHub aceita arquivos de
   até 100 MB, e o maior aqui é o vídeo, com cerca de 10 MB.
2. Em **Settings** > **Pages**, escolha **Deploy from a branch**, o ramo `main` e a pasta
   `/ (root)`, e salve.
3. Depois de alguns minutos:
   - o site fica em `https://<usuario>.github.io/<repositorio>/`;
   - cada parte fica no endereço da sua pasta, por exemplo
     `https://<usuario>.github.io/<repositorio>/caminho-do-dado/`.

## 5. Para apresentar em sala

Copie a pasta inteira num pendrive e abra o `index.html` no navegador, em tela cheia (F11). O
vídeo toca do arquivo local. Teste antes no computador da sala, com o zoom do navegador em 100%.

## 6. Dados e cuidados

- **Fonte principal:** painel de notificação de violências da Secretaria de Saúde de Campinas
  (TabNet/Sisnov/Sinan), atualizado em 16/11/2026. Filtros e conferência da planilha (SHA-256)
  estão no [README da visualização](visualizacao-girassois/README.md#3-dados).
- **Notificação não é ocorrência:** os dados mostram os casos que chegaram a um serviço e foram
  registrados.
- **Não mostramos método**, e contagens de 1 a 4 aparecem como "<5", seguindo as diretrizes da
  OMS para comunicar sobre suicídio (2023) e o cuidado com a identificação de pessoas.

## 7. Uso de inteligência artificial

Usamos o Claude (Anthropic) como apoio para escrever código, pesquisar e resumir documentos e
literatura, e redigir rascunhos de textos. As decisões de escopo, desenho e textos foram tomadas
pelo grupo, e as referências e os números foram conferidos nas fontes originais. Cada parte
descreve o uso no seu README.

## 8. Licença

| O quê | Licença |
|---|---|
| Código (`montar_site.py`, `site/*.py`, `site/modelo.html` e o código de cada parte) | [MIT](LICENSE) |
| Textos, desenhos, vídeo e som | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.pt-br) |

Dados, boletins e a ficha do Sisnov são da Prefeitura de Campinas; o limite municipal é do IBGE;
o D3 tem licença ISC; as fontes Fraunces e Inter têm a licença SIL Open Font License 1.1. Os sons
do vídeo têm as licenças dos autores, descritas no README da visualização.

## 9. Referência

D'IGNAZIO, C.; KLEIN, L. F. *Data Feminism*. Cambridge: MIT Press, 2020.
