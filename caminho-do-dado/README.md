# O caminho do dado

> **Aviso de conteúdo:** este projeto trata de tentativas de suicídio.
> **Se você precisar de ajuda, ligue 188.** O CVV (Centro de Valorização da Vida) atende de graça,
> 24 horas, também por chat e e-mail em [cvv.org.br](https://cvv.org.br).

Jogo de tabuleiro interativo que mostra o caminho de uma notificação de tentativa de suicídio
em Campinas (SP), do atendimento até o painel público da Prefeitura, e onde o caso pode se
perder em cada etapa. O recorte são as notificações de mulheres. O trabalho foi feito para a
disciplina **Feminismo de Dados**, baseada no livro *Data Feminism* (D'Ignazio & Klein, 2020).

**Grupo:** Cristina, Letízia e Rogério

> Esta pasta faz parte do repositório **Trazer à luz** (veja o [README principal](../README.md)),
> mas funciona sozinha: para reproduzir só o tabuleiro, basta copiar esta pasta.

---

## 1. Como jogar

Clique no dado, que fica acima do tabuleiro, para avançar uma casa. Cada face do dado corresponde a uma etapa do caminho, e
o painel ao lado explica o que acontece ali, onde o caso pode se perder e o que não sabemos.
Ao lado de cada casa há um buraco com um ponto de interrogação, que é a saída de quem não
segue adiante. Quando a peça chega ao centro, o dado vira girassol.

| Casa | Face do dado | Onde o caso pode sair do jogo |
|---|---|---|
| Antes do registro | – | Fora do tabuleiro, porque nunca é notificado |
| Atendimento | acesso | Não chega a um serviço |
| Reconhecimento | olhar | Ninguém percebe que foi uma tentativa |
| Ficha | ficha | É registrado só em outra ficha |
| Classificação | tipo | Entra com outra violência como principal |
| Gaveta | – | O tipo de violência fica em branco |
| Sistema | sistema | A ficha em papel não é digitada |
| Painel | recorte | Fica fora do recorte do painel |
| Chegada | – | O dado vira girassol |

Os botões "Voltar uma casa" e "Recomeçar" deixam o leitor controlar o ritmo. Cada casa traz
as fontes que sustentam o texto, com links.

## 2. Arquivos

| Arquivo | Para que serve |
|---|---|
| `index.html` | A página: desenho, animação e painel. Não é preciso mexer nela para mudar os textos. |
| `casas.csv` | Todo o conteúdo: os textos de cada casa, as saídas, os documentos e as fontes. |
| `boletim_sisnov_19_2026.pdf` | Boletim Sisnov nº 19, da Prefeitura de Campinas. Algumas casas citam este boletim, e os links abrem este arquivo. |
| `gerar_arquivo_unico.py` | Opcional. Gera `tabuleiro_arquivo_unico.html`, uma versão que abre com dois cliques no computador. |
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
e abrir o `tabuleiro_arquivo_unico.html` que ele cria.

## 4. Como mudar os textos

1. Abra `casas.csv` no Excel ou no LibreOffice. O separador é ponto e vírgula e a codificação
   é UTF-8.
2. Cada linha é uma casa. As colunas são:

| Coluna | O que guarda |
|---|---|
| `id`, `tipo` | Identificação da casa. Não mude. |
| `face` | Palavra que aparece na face do dado |
| `titulo` | Título no painel |
| `rotulo_tabuleiro` | Nome curto escrito na casa |
| `saida_tabuleiro` | Texto curto da saída tracejada |
| `acontece`, `perda`, `nao_sabemos` | Os três blocos de texto do painel |
| `doc1_rotulo`, `doc1_url`, `doc2_*` | Documentos em PDF, usados na casa da ficha |
| `fonte1_rotulo`, `fonte1_url` até `fonte4_*` | Referências. Sem URL, a fonte aparece sem link. |

3. Salve como "CSV UTF-8, separado por ponto e vírgula".

As posições das casas no desenho ficam no `index.html`, no bloco `POS`.

## 5. Decisões de design

| Decisão | Por quê |
|---|---|
| Dado e tabuleiro na mesma tela | O dado fica acima do tabuleiro, e o tabuleiro encolhe para caber na altura da janela. Numa tela de computador, dá para jogar sem rolar a página; quando o texto da casa é longo, o tabuleiro fica parado enquanto o painel rola. |
| O leitor controla o ritmo | O dado só gira quando o leitor clica, há botão para voltar, e a animação é desligada quando o sistema pede movimento reduzido. Segue a WCAG 2.2, critérios 2.2.2 e 2.3.3. |
| Primeiro o caminho guiado, depois a exploração livre | Modelo "taça de martíni" de Segel e Heer (2010) para narrativas com dados. |
| Saídas com "?" e sem números inventados | A falta de dados é mostrada como parte do resultado (Onuoha, 2016; D'Ignazio e Klein, 2020). |
| O dado avança sempre para a próxima face | Assim o tabuleiro não sugere que o caminho depende de sorte, nem que conhecemos a chance de cada saída. |
| Tom sóbrio, sem placar e com o CVV visível | Diretrizes da OMS para comunicar sobre suicídio (2023). |

## 6. Uso de inteligência artificial

Usamos o Claude (Anthropic) como apoio para escrever o código da página, pesquisar e resumir
os documentos sobre a notificação e redigir rascunhos dos textos. As decisões de escopo,
desenho e textos foram tomadas pelo grupo, e as referências foram conferidas nas fontes
originais.

## 7. Licença

| O quê | Licença |
|---|---|
| Código (`index.html` e `gerar_arquivo_unico.py`) | [MIT](LICENSE) |
| Textos e desenho | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.pt-br) |

O Boletim Sisnov nº 19 é um documento da Prefeitura de Campinas e não entra nessas licenças.
As fontes tipográficas carregadas do Google Fonts têm a licença SIL Open Font License 1.1.

## 8. Referências

- D'IGNAZIO, C.; KLEIN, L. F. *Data Feminism*. Cambridge: MIT Press, 2020.
- ONUOHA, M. *The Library of Missing Datasets*, 2016.
- SEGEL, E.; HEER, J. Narrative visualization: telling stories with data. *IEEE Transactions
  on Visualization and Computer Graphics*, v. 16, n. 6, 2010.
- W3C. *Web Content Accessibility Guidelines (WCAG) 2.2*, 2023.
- WORLD HEALTH ORGANIZATION. *Preventing suicide: a resource for media professionals*.
  Update 2023. Genebra: WHO, 2023.

As fontes de cada casa (manuais, boletins, notas técnicas e estudos) aparecem no painel da
própria casa.
