# Sons usados na sonificação

Os sons não estão neste repositório. Eles são de terceiros e foram baixados do
[Freesound](https://freesound.org). Para reproduzir o áudio:

1. Baixe os três arquivos abaixo (é preciso ter uma conta gratuita no Freesound).
2. Coloque-os, **com o nome original**, na pasta `audio/fontes/originais/`.
3. Rode `python src/preparar_sons.py`. Ele converte os arquivos para WAV 44,1 kHz,
   com o nome igual ao número do som (por exemplo, `882084.wav`).

As licenças foram conferidas nas páginas de cada som em 28/11/2026.

| Camada | Som | Autor | Licença |
|---|---|---|---|
| Pássaros (base do jardim) | [birds autumn flood plain - river Maas village Moordhuizen Netherlands 323 pm 261123_0166](https://freesound.org/s/882084/) | klankbeeld | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| Sinos de vento | [Gentle Windchimes (loop)](https://freesound.org/s/881156/) | NickTayloe | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| Toque de notificação | [Low_Hum_UI_Click_38](https://freesound.org/s/881019/) | SignatureSoundsOrg | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) |

A licença CC BY 4.0 permite usar e modificar o som, desde que se dê crédito ao autor, se
indique a licença e se diga o que foi alterado. A CC0 não exige crédito, mas mantemos o nome
por transparência.

## O que mudamos em cada som

Todos foram convertidos para WAV, 44,1 kHz, 16 bits, estéreo (`src/preparar_sons.py`). Na
sonificação (`src/sonificacao.py`):

- **Pássaros:** filtro que corta os graves abaixo de 180 Hz (ronco de vento), emenda do fim no
  começo com uma transição de 1,5 s para tocar em loop, cada ano começando num ponto diferente
  da gravação, e volume controlado pelos dados.
- **Sinos de vento:** a mesma emenda em loop e o mesmo controle de volume.
- **Toque:** volume ajustado e repetido a cada 20 notificações.

A caixinha de música não é uma gravação: ela é sintetizada pelo próprio código
(`src/sonificacao.py`, função `nota_caixinha`).
