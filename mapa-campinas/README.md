# O mapa dos distritos de saúde

> **Aviso de conteúdo:** este projeto trata de tentativas de suicídio.
> **Se você precisar de ajuda, ligue 188.** O CVV (Centro de Valorização da Vida) atende de graça,
> 24 horas, também por chat e e-mail em [cvv.org.br](https://cvv.org.br).

Mapa interativo das notificações de tentativas de suicídio de mulheres em Campinas (SP), de
janeiro de 2017 a outubro de 2026, pelos seis distritos de saúde de residência. Os distritos
são coloridos em tons de amarelo, em referência ao Setembro Amarelo. O trabalho foi feito para
a disciplina **Feminismo de Dados**, baseada no livro *Data Feminism* (D'Ignazio & Klein, 2020).

**Grupo:** Cristina, Letízia e Rogério

> Esta pasta faz parte do repositório **Trazer à luz** (veja o [README principal](../README.md)),
> mas funciona sozinha: para reproduzir só o mapa, basta copiar esta pasta.

---

## 1. Como ler o mapa

| Controle | O que faz |
|---|---|
| Incidência / Notificações | Pinta os distritos pela incidência acumulada (por 100 mil habitantes) ou pelo número de notificações |
| Todas as idades / 20 anos ou mais | Troca o recorte de idade. Sem as menores de 20 anos saem cerca de 26% das notificações |
| Clique num distrito (no mapa ou na lista) | Mostra notificações, parcela do município, posição e menores de 20 anos |
| Ver os dados em tabela | Os mesmos números, sem depender da cor |

Quanto mais escuro o amarelo, maior o valor. Os traços na barra de cores marcam o valor de cada
distrito.

**Cuidados na leitura:**
- **A incidência usa a população total do distrito** (homens e mulheres, todas as idades), como
  calcula o painel da Prefeitura. Serve para comparar distritos de tamanhos diferentes, mas
  não é uma taxa por 100 mil mulheres.
- **O Suleste foi criado em 2024** com bairros que eram do Sul e do Leste. Não sabemos como o
  painel classificou as notificações desses bairros feitas antes de 2024: se ficaram no distrito
  antigo, isso ajudaria a explicar os valores menores do Suleste.
- **Notificação não é ocorrência.** O mapa mostra os casos que chegaram a um serviço e foram
  registrados.
- **As divisas internas são aproximadas** (ver a seção 4). Servem para um mapa temático, não para
  dizer a que distrito pertence um endereço.

## 2. Arquivos

| Arquivo | Para que serve |
|---|---|
| `index.html` | A página. Não é preciso mexer nela para mudar os números. |
| `dados/notificacoes_por_distrito.csv` | Notificações e incidência de cada distrito, para todas as idades e para 20 anos ou mais. |
| `dados/distritos_saude_campinas.geojson` | Os polígonos dos seis distritos, em latitude e longitude (WGS 84), com um ponto para o rótulo. |
| `dados/limite_municipio_campinas.geojson` | O limite do município (IBGE). |
| `d3.v7.min.js` | Biblioteca D3, versão 7.8.5, usada para desenhar o mapa. Fica na pasta para a página funcionar sem internet. |
| `gerar_arquivo_unico.py` | Opcional. Gera `mapa_arquivo_unico.html`, uma versão que abre com dois cliques. |
| `metodo/` | Como os polígonos dos distritos foram feitos (seção 4). |
| `LICENSE` | A licença do código. |

## 3. Como publicar

1. Crie um repositório no GitHub e envie todos os arquivos desta pasta, mantendo a subpasta
   `dados/` (**Add file** > **Upload files**; arraste a pasta inteira).
2. Em **Settings** > **Pages**, escolha **Deploy from a branch**, o ramo `main` e a pasta
   `/ (root)`, e salve.
3. Depois de alguns minutos, a página fica disponível em
   `https://<usuario>.github.io/<nome-do-repositorio>/`.

Se você abrir o `index.html` com dois cliques, o navegador bloqueia a leitura dos arquivos da
pasta `dados/` e a página mostra um aviso. No GitHub Pages isso não acontece. Para testar no
computador, rode, dentro da pasta:

```bash
python -m http.server
```

e abra http://localhost:8000 no navegador. Outra opção é rodar `python gerar_arquivo_unico.py`
e abrir o `mapa_arquivo_unico.html` que ele cria.

## 4. De onde vêm os dados

### Números por distrito

- **Fonte:** Prefeitura Municipal de Campinas, Secretaria de Saúde. Painel de notificação de
  violências (TabNet/SISNOV/Sinan), aba "Distrito de residência":
  https://campinas.sp.gov.br/secretaria/saude/pagina/notificacao-de-violencia
- **Extração:** painel atualizado em 16/11/2026, com os mesmos filtros do vídeo: município de
  notificação Campinas, sexo feminino, violência principal tentativa de suicídio/suicídio,
  janeiro de 2017 a outubro de 2026.
- **20 anos ou mais:** segunda extração, com o filtro de faixa etária de 20 anos em diante. A
  incidência do Sul nesse recorte foi calculada pelo grupo (887 ÷ 185.039 habitantes × 100 mil).
- **Total:** 4.839 notificações com distrito de residência informado, de 4.855 no período.

Para mudar os números, abra `dados/notificacoes_por_distrito.csv` no Excel ou no LibreOffice
(separador ponto e vírgula, decimal com vírgula, codificação UTF-8) e salve no mesmo formato.

### Polígonos dos distritos

A Prefeitura não publica os limites dos distritos de saúde num formato geográfico (shapefile ou
GeoJSON). Por isso os polígonos foram feitos a partir da imagem do mapa de distritos da
Secretaria de Saúde (Devisa), encaixada no limite oficial do município (IBGE). O script
`metodo/gerar_distritos.py` refaz todo o processo:

1. separa os distritos da imagem pela cor;
2. encaixa a imagem no contorno do IBGE com uma transformação afim (algoritmo ECC do OpenCV),
   partindo da escala gráfica da imagem (10 km = 208 px, cerca de 48 m por pixel);
3. contorna cada distrito, recorta pelo limite do IBGE e converte para latitude e longitude;
4. calcula o ponto do rótulo de cada distrito (o ponto mais distante das bordas).

A sobreposição entre a imagem encaixada e o limite do IBGE é de 0,978 (IoU, medida em que 1
seria um encaixe perfeito), e a escala encontrada (48 m por pixel) bate com a escala gráfica da
imagem.

```bash
cd metodo
pip install -r requirements.txt
python gerar_distritos.py
```

| Entrada (`metodo/entrada/`) | Origem |
|---|---|
| `mapa_distritos_sms.png` | Mapa dos distritos de saúde, Secretaria Municipal de Saúde de Campinas (Devisa) |
| `limite_ibge_campinas.json` | Malha municipal do IBGE, via [luizpedone/municipal-brazilian-geodata](https://github.com/luizpedone/municipal-brazilian-geodata) |

O GeoJSON também abre no QGIS (**Camada** > **Adicionar camada** > **Adicionar camada vetorial**).

## 5. Decisões de design

| Decisão | Por quê |
|---|---|
| Tons de amarelo, do claro ao escuro | Uma só cor, que vai do claro (menos) ao escuro (mais), é a forma mais fácil de ler um valor no mapa. O amarelo lembra o Setembro Amarelo. |
| Incidência como indicador inicial | Distritos com mais moradores teriam mais notificações só por serem maiores. |
| Botão de 20 anos ou mais | O recorte de idade muda o mapa. Mostrar os dois deixa visível que o recorte é uma escolha (Princípio 6, considerar o contexto). |
| Aviso sobre o Suleste | Quando o território muda, os números mudam junto (Princípio 6). |
| Lista e tabela além do mapa | Quem não distingue bem as cores ou usa leitor de tela tem os mesmos números. |
| Sem dados de método | Diretrizes da OMS para comunicar sobre suicídio (2023). |

## 6. Uso de inteligência artificial

Usamos o Claude (Anthropic) como apoio para escrever o código da página e do script dos
polígonos e para redigir rascunhos dos textos. As decisões de escopo, desenho e textos foram
tomadas pelo grupo, e os números foram conferidos na planilha extraída do painel.

## 7. Licença

| O quê | Licença |
|---|---|
| Código (`index.html`, `gerar_arquivo_unico.py` e `metodo/gerar_distritos.py`) | [MIT](LICENSE) |
| Textos e desenho | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.pt-br) |

Os dados do painel e o mapa de distritos são da Prefeitura de Campinas, e o limite municipal é
do IBGE; eles não entram nessas licenças. O D3 tem licença ISC (Mike Bostock). As fontes
tipográficas Fraunces e Inter são carregadas do Google Fonts e têm a licença SIL Open Font
License 1.1.

## 8. Referências

- D'IGNAZIO, C.; KLEIN, L. F. *Data Feminism*. Cambridge: MIT Press, 2020.
- EVANGELIDIS, G. D.; PSARAKIS, E. Z. Parametric image alignment using enhanced correlation
  coefficient maximization. *IEEE Transactions on Pattern Analysis and Machine Intelligence*,
  v. 30, n. 10, 2008.
- WORLD HEALTH ORGANIZATION. *Preventing suicide: a resource for media professionals*.
  Update 2023. Genebra: WHO, 2023.
