# Girassóis: notificações de tentativas de suicídio de mulheres em Campinas (2017–2026)

> **Aviso de conteúdo:** este projeto trata de tentativas de suicídio.
> **Se você precisar de ajuda, ligue 188.** O CVV (Centro de Valorização da Vida) atende de graça,
> 24 horas, também por chat e e-mail em [cvv.org.br](https://cvv.org.br).

Visualização em vídeo com sonificação das notificações de tentativas de suicídio de mulheres
em Campinas (SP), de janeiro de 2017 a outubro de 2026. O trabalho foi feito para a disciplina
**Feminismo de Dados**, baseada no livro *Data Feminism* (D'Ignazio & Klein, 2020), com foco
nos princípios **abraçar o pluralismo** e **tornar o trabalho visível**.

**Grupo:** Cristina, Letízia e Rogério

> Esta pasta faz parte do repositório **Trazer à luz** (veja o [README principal](../README.md)),
> mas funciona sozinha: para reproduzir só o vídeo e a sonificação, basta copiar esta pasta.

**Vídeo:** [assista no YouTube](https://www.youtube.com/watch?v=OEnffoy4wes)

---

## Sumário

1. [Como ler o vídeo](#1-como-ler-o-vídeo)
2. [Como ouvir o som](#2-como-ouvir-o-som)
3. [Dados](#3-dados)
4. [Como reproduzir](#4-como-reproduzir)
5. [Estrutura do repositório](#5-estrutura-do-repositório)
6. [Decisões e fundamentação](#6-decisões-e-fundamentação)
7. [Créditos](#7-créditos)
8. [Uso de inteligência artificial](#8-uso-de-inteligência-artificial)
9. [Referências](#9-referências)
10. [Licença](#10-licença)

---

## 1. Como ler o vídeo

Cada ano vira um dia: o sol nasce em janeiro e se põe em dezembro. Enquanto ele atravessa o céu,
nascem girassóis no campo, um para cada 10 notificações.

| Elemento | O que representa |
|---|---|
| 🌻 Girassol | 10 notificações |
| 🌱 Broto | O resto que ainda não completou 10 |
| Fileira | Um ano. 2017 fica no fundo e 2026 na frente; quanto mais longa a fileira, mais notificações |
| Número na ponta da fileira | Total de notificações do ano até aquele momento |
| Sol e céu | O brilho acompanha a média mensal de notificações do ano |
| Nome acima do sol | O mês |
| Noite entre os anos | Mostra o total do ano que terminou |
| "Notificações desde 2017" | Total acumulado desde janeiro de 2017 |
| `2026*` | Ano incompleto: os dados vão só até outubro |

O vídeo tem 1:51, em 1920×1080 e 24 quadros por segundo. Cada mês dura 0,75 s e cada noite
1,25 s. Termina com uma tela de 6 s com o contato do CVV.

## 2. Como ouvir o som

O som é gerado a partir dos mesmos dados, com as mesmas regras do início ao fim. A ideia é que
ele "fale por si": mais sons e mais volume significam mais notificações.

| O que se ouve | O que representa |
|---|---|
| **Toques de notificação** | Um toque a cada 20 notificações (a cada dois girassóis), no mesmo instante do vídeo. Mais toques por segundo significam mais casos naquele mês. |
| **Volume geral** | A média mensal de notificações do ano. O volume percebido é proporcional a ela: 2020, o ano mais baixo, soa bem mais baixo que 2026, o mais alto. |
| **Pássaros** | A base do "jardim". Tocam em todos os anos. |
| **Caixinha de música** | Vai aparecendo aos poucos quando a média passa de 15 notificações por mês e chega ao volume cheio em 30. |
| **Sinos de vento** | Vão aparecendo aos poucos entre 40 e 60 notificações por mês. |
| **Silêncio** | A abertura, as noites entre os anos, os meses ainda sem dados de 2026 e a tela final. |

A **altura** das notas (grave ou agudo) **não** representa dados. A caixinha toca sempre o mesmo
arpejo, na escala pentatônica de ré menor, só para marcar a passagem dos meses.

Na prática, 2019 e 2020, os anos com menos notificações, soam quase vazios: pássaros
baixinhos, uma caixinha quase inaudível e 9 a 10 toques no ano. De 2023 em diante o jardim
fica cheio, com sinos e 36 a 42 toques por ano.

| Ano | Média por mês | Volume (dB) | Toques | Caixinha | Sinos |
|---|---|---|---|---|---|
| 2017 | 21,6 | −18,5 | 12 | 0,44 | – |
| 2018 | 26,2 | −15,7 | 15 | 0,75 | – |
| 2019 | 17,3 | −21,7 | 10 | 0,16 | – |
| 2020 | 16,2 | −22,6 | 9 | 0,08 | – |
| 2021 | 25,8 | −16,0 | 15 | 0,72 | – |
| 2022 | 36,1 | −11,1 | 21 | 1 | – |
| 2023 | 60,2 | −3,7 | 36 | 1 | 1 |
| 2024 | 66,0 | −2,4 | 39 | 1 | 1 |
| 2025 | 70,2 | −1,5 | 42 | 1 | 1 |
| 2026* | 77,8 | 0,0 | 38 | 1 | 1 |

O volume é medido em relação a 2026, o ano mais alto. Os números da caixinha e dos sinos são
o peso de cada camada, de 0 (não toca) a 1 (volume cheio). Os pássaros têm peso 1 em todos os
anos. É a mesma tabela que o `sonificacao.py` mostra na tela quando termina.

**Inspiração:** *Two Trains*, de Brian Foo (Data-Driven DJ, 2015), em que o volume e o número
de instrumentos crescem com a renda ao longo de uma linha de metrô de Nova York.

## 3. Dados

- **Fonte:** Prefeitura Municipal de Campinas, Secretaria de Saúde. Painel de notificação de
  violências (TabNet/SISNOV/Sinan):
  https://campinas.sp.gov.br/secretaria/saude/pagina/notificacao-de-violencia
- **Arquivo:** `dados/Painel_Violencias_Campinas_filtrado.xlsx`, aba `Mensal`, extraído do
  painel atualizado em 16/11/2026.
- **SHA-256 do arquivo:** `93a2ba41b0a5fecd3c462c28f95642ea0fcefc97ee3df0869d3e1f30d41bb0cc`.
  Serve para conferir que é exatamente a mesma planilha.
- **Filtros aplicados no painel:**
  - município de notificação: Campinas;
  - distrito de residência: todos;
  - raça/cor: todas;
  - sexo: feminino;
  - faixa etária: todas;
  - violência principal: tentativa de suicídio/suicídio.

| Ano | Notificações | Média por mês |
|---|---|---|
| 2017 | 259 | 21,6 |
| 2018 | 315 | 26,2 |
| 2019 | 208 | 17,3 |
| 2020 | 195 | 16,2 |
| 2021 | 309 | 25,8 |
| 2022 | 433 | 36,1 |
| 2023 | 723 | 60,2 |
| 2024 | 792 | 66,0 |
| 2025 | 843 | 70,2 |
| 2026* | 778 | 77,8 |
| **Total** | **4.855** | |

\* Janeiro a outubro de 2026. Dados preliminares.

**Cuidados na leitura:**
- **Notificação não é o mesmo que ocorrência.** O dado mostra os casos que chegaram a um serviço
  e foram registrados. Menos notificações não significa necessariamente menos casos. Em 2020,
  por exemplo, o acesso aos serviços de saúde diminuiu por causa da pandemia.
- **2026 está incompleto.** Por isso o vídeo e o som usam a **média mensal** de cada ano, e não
  o total. Outubro de 2026 pode ainda estar incompleto.
- **Dezembro de 2024** (34 notificações) está bem abaixo dos meses vizinhos. Ainda não sabemos
  o motivo.

## 4. Como reproduzir

Testado com Python 3.13.

Primeiro, baixe o repositório. Quem não usa git pode clicar no botão verde **Code**, no alto
da página do repositório, e depois em **Download ZIP**. Descompacte o arquivo e abra um terminal
dentro da pasta `visualizacao-girassois`. Quem usa git pode clonar o repositório:

```bash
# 1. Baixe o repositório e entre na pasta
git clone [ENDEREÇO DO REPOSITÓRIO]
cd trazer-a-luz/visualizacao-girassois

# 2. Crie e ative um ambiente virtual
python -m venv .venv
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# Linux/macOS:
source .venv/bin/activate

# 3. Instale as bibliotecas
pip install -r requirements.txt

# 4. Gere o vídeo (sem som). Leva alguns minutos.
python src/girassois.py
#    -> saida/girassois_ate_2026.mp4 e saida/partitura_eventos.csv

# 5. Baixe os sons (ver audio/fontes/BAIXAR_SONS.md) e converta-os
python src/preparar_sons.py

# 6. Gere o som e junte-o ao vídeo
python src/sonificacao.py
#    -> saida/sonificacao.wav e saida/girassois_sonificacao.mp4
```

O código não sorteia nada. Com os mesmos dados e os mesmos sons, o resultado é sempre o mesmo.

O site do projeto usa uma cópia comprimida do vídeo final, em `../midia/girassois_sonificacao.mp4`
(H.264, cerca de 10 MB, para caber no limite de arquivos do GitHub e carregar mais rápido).

**Atalhos úteis:**
- `python src/girassois.py --t 60` gera só a imagem do segundo 60, para testes.
- `python src/girassois.py --ate-ano 2019` gera o vídeo só até 2019.
- Os volumes e os pontos de entrada de cada som estão em `config/camadas.csv`. Dá para mudar
  sem mexer no código.

## 5. Estrutura do repositório

```
visualizacao-girassois/
├── README.md
├── requirements.txt
├── src/
│   ├── girassois.py        # vídeo: campo de girassóis, sol, textos, tela final
│   ├── sonificacao.py      # som: regras da sonificação e mixagem
│   └── preparar_sons.py    # converte os sons baixados para WAV 44,1 kHz
├── config/
│   └── camadas.csv         # camadas sonoras: arquivo, volume e ponto de entrada
├── dados/
│   └── Painel_Violencias_Campinas_filtrado.xlsx
├── fontes/                 # fonte Inter (licença SIL OFL 1.1)
├── audio/fontes/
│   ├── BAIXAR_SONS.md      # quais sons baixar, onde colocar e licenças
│   ├── originais/          # os sons baixados (não versionados)
│   └── wav/                # os sons convertidos (gerada, não versionada)
├── prototipos/             # versões anteriores do som (registro do processo)
│   ├── README.md           # o que mudou de uma versão para outra
│   ├── v0_twotone/
│   ├── testes_notificacao/
│   ├── v1_sintetico/
│   ├── v2_jardim_com_voz/
│   └── v3_limiares/
└── saida/                  # gerada pelos scripts (não versionada)
```

## 6. Decisões e fundamentação

Resumo das principais escolhas. A matriz completa de decisões fica no relatório do projeto.

| Decisão | Escolha | Fundamento |
|---|---|---|
| Unidade visual | 1 girassol = 10 notificações | Contagem visível e concreta. Cada flor representa pessoas, não só uma barra. |
| Tempo | 1 ano = 1 dia | Metáfora de passagem do tempo. O sol dá a ideia de ciclo e de continuidade. |
| Medida anual | Média mensal, não total | 2026 tem só 10 meses de dados; o total faria o ano parecer menor do que é. |
| Representar a quantidade no som | Número de toques + volume + camadas | Velocidade e quantidade de eventos são pistas fortes de urgência (Hellier et al., 1993). Usar duas dimensões juntas reforça a percepção (Peres & Lane, 2003). Mais instrumentos para mais dado segue Foo (2015). |
| Não usar a altura para dados | Altura fixa | Os ouvintes se dividem sobre se o agudo deve significar "mais" ou "menos" (Walker, 2002; Neuhoff, 2019). |
| Volume | Volume percebido proporcional ao dado | Lei de Stevens: o volume percebido dobra a cada +10 dB. |
| Camadas entram aos poucos | Peso de 0 a 1 entre dois limites | Evita que uma diferença pequena nos dados vire um salto no som (ver `prototipos/v3_limiares`). |
| Toques sempre audíveis | O volume dos toques varia só 1/3 da variação do jardim | O dado está na quantidade de toques. Nenhum toque pode sumir, nem nos anos mais baixos (Brewster: sons não devem ser encobertos). |
| Timbres de jardim | Pássaros, caixinha de música, sinos | Escolha estética e narrativa, sem relação com os dados: "um jardim que vai sendo invadido por notificações". Segue a intencionalidade de Lenzi & Ciuccarelli (2020) e a ênfase em esperança da OMS (2023). |
| Tela final | Contato do CVV | Diretrizes da OMS para comunicar sobre suicídio: sempre indicar onde buscar ajuda. |

## 7. Créditos

- **Dados:** Prefeitura Municipal de Campinas, Secretaria de Saúde.
- **Sons:** baixados do [Freesound](https://freesound.org). Licenças conferidas nas páginas
  de cada som em 28/11/2026. O que mudamos em cada um está em
  [`audio/fontes/BAIXAR_SONS.md`](audio/fontes/BAIXAR_SONS.md).
  - Pássaros: [*birds autumn flood plain - river Maas village Moordhuizen Netherlands 323 pm 261123_0166*](https://freesound.org/s/882084/),
    de klankbeeld. Licença [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  - Sinos de vento: [*Gentle Windchimes (loop)*](https://freesound.org/s/881156/), de NickTayloe.
    Licença [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  - Toque: [*Low_Hum_UI_Click_38*](https://freesound.org/s/881019/), de SignatureSoundsOrg.
    Licença [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) (domínio público).
  - Caixinha de música: sintetizada pelo próprio código, sem gravação de terceiros.
- **Fonte tipográfica:** Inter, de Rasmus Andersson e The Inter Project Authors,
  licença SIL Open Font License 1.1 (`fontes/OFL.txt`).
- **Inspiração:** *Two Trains*, de Brian Foo (Data-Driven DJ).

## 8. Uso de inteligência artificial

Usamos o Claude (Anthropic) como apoio para:
- escrever e corrigir o código em Python;
- pesquisar e resumir a literatura sobre sonificação;
- simular alternativas (protótipos de imagem e som);
- redigir rascunhos de textos.

Todas as decisões de escopo, desenho, sons e textos foram tomadas pelo grupo. As opções
propostas foram discutidas, testadas de ouvido e, várias vezes, rejeitadas (ver `prototipos/`).
As referências citadas foram conferidas nas fontes originais.

## 9. Referências

- D'IGNAZIO, C.; KLEIN, L. F. *Data Feminism*. Cambridge: MIT Press, 2020.
- FOO, B. *Two Trains: Sonification of Income Inequality on the NYC Subway*. Data-Driven DJ, 2015.
- HELLIER, E.; EDWORTHY, J.; DENNIS, I. Improving auditory warning design: quantifying and
  predicting the effects of different warning parameters on perceived urgency.
  *Human Factors*, v. 35, n. 4, 1993.
- HERMANN, T.; HUNT, A.; NEUHOFF, J. G. (org.). *The Sonification Handbook*. Berlim: Logos, 2011.
- LENZI, S.; CIUCCARELLI, P. Intentionality and design in the data sonification of social issues.
  *Big Data & Society*, v. 7, n. 2, 2020.
- NEUHOFF, J. G. Is sonification doomed to fail? In: *ICAD*, 2019.
- PERES, S. C.; LANE, D. M. Sonification of statistical graphs. In: *ICAD*, 2003.
- WALKER, B. N. Magnitude estimation of conceptual data dimensions for use in sonification.
  *Journal of Experimental Psychology: Applied*, v. 8, n. 4, 2002.
- WORLD HEALTH ORGANIZATION. *Preventing suicide: a resource for media professionals*.
  Update 2023. Genebra: WHO, 2023.

## 10. Licença

O trabalho usa duas licenças, porque a Creative Commons recomenda não usar as licenças dela
para código.

| O quê | Licença | O que permite |
|---|---|---|
| Código (`src/` e `prototipos/`) | [MIT](LICENSE) | Usar, copiar e modificar, inclusive para fins comerciais, mantendo o aviso de autoria |
| Vídeo, som, textos e documentação | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.pt-br) | Compartilhar e adaptar dando crédito ao grupo, sem uso comercial |

Algumas partes têm licença própria e não entram nas licenças acima:

- **Dados:** públicos, da Prefeitura Municipal de Campinas.
- **Sons do Freesound:** licenças dos autores (CC BY 4.0 e CC0), descritas em
  [`audio/fontes/BAIXAR_SONS.md`](audio/fontes/BAIXAR_SONS.md). Eles não estão no repositório.
- **Fonte Inter:** SIL Open Font License 1.1 ([`fontes/OFL.txt`](fontes/OFL.txt)).
