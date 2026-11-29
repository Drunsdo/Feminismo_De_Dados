# Análises com os microdados do DATASUS

> **Aviso de conteúdo:** este projeto trata de tentativas de suicídio.
> **Se você precisar de ajuda, ligue 188.** O CVV (Centro de Valorização da Vida) atende de graça,
> 24 horas, também por chat e e-mail em [cvv.org.br](https://cvv.org.br).

Três notebooks que comparam as notificações de tentativa de suicídio de mulheres em Campinas
com outros sistemas de saúde (internações e óbitos), com o estado de São Paulo, com o Brasil e
com outras cidades paulistas. O trabalho foi feito para a disciplina **Feminismo de Dados**,
baseada no livro *Data Feminism* (D'Ignazio & Klein, 2020).

**Grupo:** Cristina, Letízia e Rogério

> Esta pasta faz parte do repositório **Trazer à luz** (veja o [README principal](../README.md)),
> mas funciona sozinha: para refazer só as análises, basta copiar esta pasta.

---

## 1. O que cada notebook faz

| Notebook | O que faz | Tempo |
|---|---|---|
| `01_baixar_dados_datasus.ipynb` | Baixa do FTP do DATASUS o Sinan (violências), o SIM (óbitos) e o SIH (internações), e do IBGE a população do Censo 2022. Guarda só o recorte do projeto em arquivos `.parquet`. | 20 a 40 min |
| `02_comparacoes.ipynb` | Painel × Sinan; notificações, internações e óbitos (a "pirâmide"); perfil por sexo; crescimento das notificações × dos óbitos; cidades paulistas. | segundos |
| `03_qualidade_e_checagem.ipynb` | Campos em branco ou "ignorado"; "ocorreu outras vezes?" por ano; intenção registrada nas internações; mortes de intenção indeterminada; conferência de números citados pelo grupo. | segundos |

Os notebooks foram feitos para o Google Colab. Para rodar no computador, troque a célula "Pasta
do projeto" por um caminho local e, no 01, a pasta `BRUTOS`.

## 2. Como reproduzir

1. Abra o `01` no Colab (**Arquivo** > **Fazer upload de notebook**) e rode tudo. Ele pede
   acesso ao Google Drive e salva tudo na pasta `MO810_sisnov`.
2. Coloque na mesma pasta a planilha do painel
   (`../visualizacao-girassois/dados/Painel_Violencias_Campinas_filtrado.xlsx`).
3. Rode o `02` e o `03`. A última célula de cada um grava `resultados_02.json` e
   `resultados_03.json`, e as figuras ficam em `figuras/`.
4. Copie os dois JSON para `resultados/` desta pasta e rode `python montar_site.py` na raiz do
   repositório. Os cartões 7 a 12 da aba Comparações do site são calculados desses arquivos.

## 3. Arquivos

| Arquivo | Para que serve |
|---|---|
| `01_…`, `02_…`, `03_….ipynb` | Os notebooks. |
| `resultados/resultados_02.json` e `resultados_03.json` | As tabelas que os notebooks produziram e que o site usa. |
| `figuras/` | As figuras em PNG que os notebooks geram. Servem para o relatório e para registro; o site desenha os seus próprios gráficos a partir dos JSON. |
| `LICENSE` | A licença do código. |

## 4. Definições

| Sistema | O que contamos | Observação |
|---|---|---|
| **Sinan** (violências) | Fichas com "lesão autoprovocada = sim" (`LES_AUTOP = 1`), o critério dos boletins do Ministério da Saúde | Junta tentativa de suicídio e autolesão sem intenção suicida |
| **SIH/SUS** (internações) | AIHs normais com X60–X84 em qualquer campo de diagnóstico | Só a rede SUS. A causa externa costuma ficar no diagnóstico secundário |
| **SIM** (óbitos) | Causa básica X60–X84 (suicídio) e Y10–Y34 (intenção indeterminada) | Arquivos por UF de residência |
| **IBGE** | Mulheres residentes no Censo 2022 (SIDRA, tabela 9514) | Mesmo denominador para todos os anos |

O último ano baixado é preliminar no Sinan e no SIM.

## 5. Principais resultados (dados baixados em 29/11/2026)

- **A pirâmide.** Em 2022–2024, para cada mulher de Campinas que morreu por suicídio houve 33,6
  notificações e 1,3 internação no SUS com a causa registrada. Entre os homens, 4,5 notificações
  por óbito. Mulheres são 70% das notificações e 23% dos óbitos.
- **Mais notificação.** No estado de SP, as notificações de mulheres cresceram 3,4 vezes de 2017 a
  2025, e os óbitos, 1,2 vez. Em Campinas e no Brasil o crescimento das notificações foi parecido
  (3,4 vezes).
- **Outras cidades.** Campinas é a 19ª de 42 cidades paulistas com 100 mil mulheres ou mais em
  notificação por 100 mil mulheres (138 por ano; mediana 132). Fora da Grande São Paulo, a
  notificação varia entre as cidades cerca de duas vezes mais que a taxa de óbito.
- **Painel × Sinan.** Os dois ficam a menos de 5% um do outro na maioria dos anos; as exceções são
  2020, 2022 e 2025.
- **Campos vazios.** "Ocorreu outras vezes?" fica sem resposta em 39% das fichas de Campinas,
  contra 18% no estado; o estado melhorou ao longo dos anos e Campinas não.
- **Intenção indeterminada.** Para cada 100 suicídios de mulheres registrados no estado de SP há
  182 mortes de intenção indeterminada; em Campinas, 82.
- **Conferência.** Os microdados dão 116.269 notificações de violência autoprovocada no Brasil em
  2021 (70,1% de mulheres). O número citado pelo grupo era 114.159 (70,3%): a diferença, de 1,8%,
  vem das atualizações da base.

## 6. Limitações

- **Volumes, não pessoas.** Os sistemas não se cruzam: a mesma mulher pode estar no Sinan, no SIH e
  no SIM, ou só num deles.
- **A pirâmide não mede subnotificação.** As estimativas da OMS de muitas tentativas por suicídio
  incluem as que nunca chegam a um serviço; a nossa razão conta só o que virou registro.
- **Taxa de óbito na Grande São Paulo.** Ali muitas mortes ficam como intenção indeterminada, o que
  derruba a taxa de suicídio (a da capital é 0,7 por 100 mil mulheres). Por isso a variação entre
  cidades também é calculada sem a Grande SP.
- **Intenção nas internações (seção 3 do notebook 03).** A primeira versão juntava picadas de
  animais peçonhentos (T63) e efeitos adversos de remédio em uso normal (Y40–Y59) com as
  intoxicações, o que inflava a categoria "outra causa externa". A versão desta pasta já corrige
  o recorte, mas os resultados em `resultados_03.json` ainda são da versão antiga. Por isso essa
  análise não entra no site até ser refeita.
- **Sexo binário.** Os três sistemas registram sexo como masculino ou feminino; só o Sinan tem
  identidade de gênero, num campo separado e muitas vezes vazio.

## 7. Uso de inteligência artificial

Usamos o Claude (Anthropic) como apoio para escrever o código dos notebooks e para revisar a
interpretação dos resultados. As decisões de recorte e de interpretação foram tomadas pelo grupo,
e os números citados de outras fontes foram conferidos nos microdados.

## 8. Licença

| O quê | Licença |
|---|---|
| Código (notebooks) | [MIT](LICENSE) |
| Textos e figuras | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.pt-br) |

Os microdados são públicos, do DATASUS (Ministério da Saúde) e do IBGE.
