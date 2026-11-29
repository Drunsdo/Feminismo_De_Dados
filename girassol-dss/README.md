# O girassol dos determinantes

> **Aviso de conteúdo:** este projeto trata de tentativas de suicídio.
> **Se você precisar de ajuda, ligue 188.** O CVV (Centro de Valorização da Vida) atende de graça,
> 24 horas, também por chat e e-mail em [cvv.org.br](https://cvv.org.br).

Página interativa que mostra as camadas da vida que influenciam a saúde de uma pessoa e
quanto delas a ficha de notificação de violências de Campinas (SP) consegue registrar. O
recorte são as notificações de tentativas de suicídio de mulheres. O trabalho foi feito para
a disciplina **Feminismo de Dados**, baseada no livro *Data Feminism* (D'Ignazio & Klein, 2020).

**Grupo:** Cristina, Letízia e Rogério

> Esta pasta faz parte do repositório **Trazer à luz** (veja o [README principal](../README.md)),
> mas funciona sozinha: para reproduzir só o girassol dos determinantes, basta copiar esta pasta.

---

## 1. Como ler o girassol

O desenho segue o modelo de determinantes sociais da saúde da Organização Mundial da Saúde
(Solar e Irwin, 2010). Determinantes sociais da saúde são as condições em que as pessoas
nascem, crescem, vivem, trabalham e envelhecem, e também as forças que moldam essas
condições.

| Parte do girassol | O que representa |
|---|---|
| Miolo | A mulher que chegou a um serviço de saúde |
| Anel verde | Determinantes intermediários: fatores psicossociais, sistema de saúde, comportamentos e biologia, condições materiais |
| Pétalas | Posição social: gênero, raça/cor, escolaridade, ocupação, renda e classe social |
| Caule | Coesão social, que atravessa todas as camadas |
| Faixa externa | Contexto político e econômico: proteção social, desigualdade econômica, racismo estrutural e normas de gênero |

A cor de cada parte diz se a informação chega até os dados.

| Cor | Significado | Partes |
|---|---|---|
| Cheia | Está na ficha e aparece nos painéis da prefeitura | Miolo, gênero, raça/cor e escolaridade |
| Só o contorno | Está na ficha, mas não aparece nos painéis ou aparece só em parte | Ocupação e as quatro partes do anel verde |
| Vazia e tracejada | Não está na ficha | Renda, classe social, coesão social e toda a faixa externa |

Ao clicar numa parte, um painel mostra o que ela é, o que os estudos dizem sobre ela e o
suicídio de mulheres, e se a ficha registra essa informação. O painel traz links para a
folha da ficha onde fica o campo citado e para a página do manual que explica como
preenchê-lo. O botão "Percorrer do centro para fora" passa por todas as partes em ordem.

## 2. Arquivos

| Arquivo | Para que serve |
|---|---|
| `index.html` | A página. Não é preciso mexer nela para mudar os textos. |
| `determinantes.csv` | Todo o conteúdo: cada parte do girassol, sua cor, os textos e as fontes. |
| `ficha_sisnov_sinan2015.pdf` | A ficha de notificação do Sisnov, versão de 01/12/2014. Os links do painel abrem este arquivo. |
| `gerar_arquivo_unico.py` | Opcional. Gera `girassol_arquivo_unico.html`, uma versão que abre com dois cliques no computador. |
| `LICENSE` | A licença do código. |

## 3. Como publicar

1. Crie um repositório no GitHub e envie todos os arquivos desta pasta, sem subpastas
   (**Add file** > **Upload files**).
2. Em **Settings** > **Pages**, escolha **Deploy from a branch**, o ramo `main` e a pasta
   `/ (root)`, e salve.
3. Depois de alguns minutos, a página fica disponível em
   `https://<usuario>.github.io/<nome-do-repositorio>/`.

Se você abrir o `index.html` com dois cliques, o navegador bloqueia a leitura do CSV e a
página fica vazia. No GitHub Pages isso não acontece. Para testar no computador, rode, dentro
da pasta:

```bash
python -m http.server
```

e abra http://localhost:8000 no navegador. Outra opção é rodar `python gerar_arquivo_unico.py`
e abrir o `girassol_arquivo_unico.html` que ele cria.

## 4. Como mudar os textos

1. Abra `determinantes.csv` no Excel ou no LibreOffice. O separador é ponto e vírgula e a
   codificação é UTF-8.
2. Cada linha é uma parte do girassol. As colunas são:

| Coluna | O que guarda |
|---|---|
| `id` | Identificação da parte. Não mude. |
| `parte` | Onde a linha aparece: `miolo`, `anel`, `petala`, `caule` ou `faixa` |
| `ordem` | Posição no percurso e no desenho, da esquerda para a direita |
| `rotulo` | Nome curto que aparece no desenho |
| `titulo` | Título no painel |
| `estado` | A cor: `cheia`, `contorno` ou `vazia` |
| `o_que_e`, `literatura`, `ficha` | Os três blocos de texto do painel |
| `ficha_folhas` | Folha da ficha (1 ou 2) onde ficam os campos citados, por exemplo `1, 2` |
| `manual_paginas` | Páginas do manual de preenchimento que explicam esses campos, por exemplo `4, 12` |
| `fonte1_rotulo`, `fonte1_url` até `fonte3_*` | Referências. Sem URL, a fonte aparece sem link. |

3. Salve como "CSV UTF-8, separado por ponto e vírgula".

Mudar o `estado` de uma linha muda a cor da parte no desenho e a contagem na visão geral.

## 5. De onde vêm as informações

- **Modelo:** Solar e Irwin (2010), modelo da Comissão de Determinantes Sociais da Saúde da OMS.
- **Campos da ficha:** conferidos na ficha do Sisnov (`ficha_sisnov_sinan2015.pdf`) e no
  [manual instrutivo da ficha](http://sisnov.campinas.sp.gov.br/pdf/instrutivo_sisnov-2015.pdf),
  ambos da Prefeitura de Campinas. A ficha vai junto com o site porque não encontramos um
  endereço oficial dela na internet.
- **Estudos:** cada parte cita suas fontes no painel, com o tipo de estudo (revisão
  sistemática, estudo ecológico, caso-controle, documento oficial).

## 6. Uso de inteligência artificial

Usamos o Claude (Anthropic) como apoio para escrever o código da página, pesquisar e resumir
a literatura e redigir rascunhos dos textos. As decisões de escopo, desenho e textos foram
tomadas pelo grupo, e as referências foram conferidas nas fontes originais.

## 7. Licença

| O quê | Licença |
|---|---|
| Código (`index.html` e `gerar_arquivo_unico.py`) | [MIT](LICENSE) |
| Textos e desenho | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.pt-br) |

A ficha e o manual do Sisnov são documentos da Prefeitura de Campinas e não entram nessas
licenças. As fontes tipográficas Fraunces e Inter são carregadas do Google Fonts e têm a
licença SIL Open Font License 1.1.

## 8. Referências

D'IGNAZIO, C.; KLEIN, L. F. *Data Feminism*. Cambridge: MIT Press, 2020.

SOLAR, O.; IRWIN, A. *A conceptual framework for action on the social determinants of
health*. Genebra: Organização Mundial da Saúde, 2010.
