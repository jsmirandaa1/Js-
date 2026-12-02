# Plano – Crescimento nas redes com GTA 6 (memória do projeto)

Última atualização: 28/11/2026 (nova frente: canal dark "Por Que o Brasil?"). Lançamento do GTA 6: 19/11/2026.

## Quem é o criador
- TikTok @jhonlivesx com ~34k seguidores **não gamers** (público aleatório). Também tem canal no YouTube. Está começando agora no nicho de games.
- Conteúdo em **português BR**, estilo **zoeira**.
- Tempo disponível: **só à noite, das 19h em diante** (trabalha de madrugada e durante o dia).
- Tem **PS5 + GTA 6 (pré-download)**, placa de captura e OBS (ainda se enrolando com o OBS). Quer fazer live na **Twitch**.
- Desconfortável em mostrar o rosto → formato escolhido: **Shorts de curiosidades narrados com voz de IA** (ElevenLabs). Ele grava a voz e manda; o Claude monta o vídeo.

## Estratégia decidida
- Mesmo vídeo vertical em **TikTok, YouTube Shorts e Instagram Reels**.
- Duração **65–75s** (TikTok só monetiza vídeo com mais de 1 min).
- Referências analisadas: **Hazard** (@HazardousHDTV, 727k – formatos repetíveis: X vs Y, "fases de", "faça isso agora", "ninguém usa", dinheiro; capas com texto grande em 2 cores; volume altíssimo) e **TGG** (@TGG_, 2,37M – humor/esquetes, legenda palavra por palavra). Fórmula: formato do Hazard + zoeira do TGG + jeitinho brasileiro.
- Meta: **2 vídeos por dia**.
- Futuro: usar o **gameplay dele** (mais seguro que trailer e exclusivo); considerar TikTok LIVE além da Twitch.

## O que já foi feito
| Vídeo | Status | Arquivo |
|---|---|---|
| "7 coisas que você precisa saber antes de jogar GTA 6" | **Postado em 18/11** | `videos/7coisas_gta6.mp4` |
| "As 5 fases de quem esperou o GTA 6" | Pronto, ainda não postado (sugestão: 18/11 à noite) | `videos/5fases_gta6.mp4` |

- Roteiros: `roteiros/shorts-gta6-lancamento.md`
- Legendas dos posts (TikTok / Reels / Shorts): `roteiros/legendas-posts.md`
- O "7 coisas" diz "hoje à meia-noite" → só serve pra postar em 18/11.

## Próximos passos (ordem)
1. Confirmar se o "5 fases" foi postado e saber como foram os 2 primeiros posts (views, retenção, comentários) e ajustar.
2. **"Segredos do GTA 6 que ninguém te contou"** (prometido no fim do "7 coisas") – idealmente com gameplay dele gravado após o lançamento.
3. Banco de ideias pendente:
   - "GTA 5 vs GTA 6: o que mudou em 13 anos"
   - "Mude ISSO antes de jogar GTA 6" (configurações)
   - "Primeiro dinheiro FÁCIL no GTA 6"
   - "Jason ou Lúcia: quem é melhor?"
   - "O que acontece se você… no GTA 6" (série)
   - "Preço das coisas: GTA 6 vs Brasil" (carro do jogo vs Tabela Fipe)
   - "Coisas que só brasileiro faria no GTA 6"
   - "As fases de jogar GTA 6 de madrugada"
   - "GTA 6 é mais realista que o Brasil?"
   - Formatos fixos: X vs Y, As fases de…, Ninguém usa isso, Respondendo comentário.
4. Montar calendário das 2 primeiras semanas pós-lançamento.

## Como os vídeos são montados (técnico)
- Scripts em `tools/`: `build_7coisas.py`, `build_5fases.py`, `capw.py` (legenda por palavra), `asr.py` (transcrição).
- Pipeline: narração mp3 → `asr.py` (faster-whisper "small", pt, `word_timestamps`) gera `voz_words.json` → legenda ASS palavra por palavra (fonte Anton) → cortes 9:16 do trailer/screenshots → overlays PNG (títulos, carimbos, barra de download, relógio) → trilha synthwave **gerada no próprio script** (sem direitos autorais) com ducking → ffmpeg.
- **Atenção:** a voz do ElevenLabs costuma ler o **título** no começo. Sempre transcrever com Whisper antes de sincronizar (nunca estimar por pausas).
- Material oficial: kit de imprensa da Rockstar (`https://www.rockstargames.com/VI/media`): `GTAVI_Launch_Trailer.mp4`, `GTAVI_Pre-Load_Now.mp4`, `GTAVI_Screenshots.zip`. Não está no repositório (pesado): baixar de novo para uma pasta de trabalho com a estrutura `rs/tr/...` esperada pelos scripts. Fonte Anton: pacote npm `@fontsource/anton` (converter .woff → .ttf com fontTools).
- Ambiente de nuvem "**Js-**" libera: rockstargames.com, media-rockstargames-com.akamaized.net, huggingface.co e CDNs do HF (necessário pro Whisper; usar `HF_HUB_DISABLE_XET=1`). YouTube é bloqueado.
- Sempre conferir quadros do vídeo final antes de entregar (sincronia legenda × fala × cena).

---

# Frente 2 – Canal dark "Por Que o Brasil?" (decidido em 28/11/2026)

**Por quê:** o usuário não quer canal dark de GTA 6 (medo de não monetizar) e quer um tema com **risco mínimo de desmonetização**. Escolha: curiosidades e explicações do dia a dia brasileiro ("Por que o Brasil é assim?"), com roteiro original, visual 100% desenhado no script, voz TTS fixa e trilha sintetizada.

- Plano completo do canal (nomes, identidade visual, regras anti-desmonetização, banco de 10 episódios, legendas): `roteiros/porque-o-brasil.md`
- **Voz:** Piper TTS pt_BR **"faber"** (escolhida pelo Claude; amostras de faber, cadu e jeff em `roteiros/amostras-voz/`). Gerar com `tools/tts_piper.sh texto.txt work/pqbr`. Números por extenso e siglas soletradas no texto do TTS.
- **Montagem:** `WORK=work/pqbr python3 tools/build_pqbr_tomada.py`. O script desenha os motion graphics em PIL, alinha a legenda com o texto exato do roteiro (difflib × Whisper), gera trilha pizzicato e sfx e exporta vídeo + capa. A fonte Anton.ttf precisa estar no WORK. Para um novo episódio, copiar o script e trocar `DISP` + bloco de cenas.
- Pexels: o acesso via proxy retornou "Invalid API key" em 28/11. Por isso os visuais foram 100% desenhados (o que é até melhor contra desmonetização).

| Vídeo | Status | Arquivo |
|---|---|---|
| EP01 "Por que a tomada brasileira é diferente de todas?" | Pronto, não postado | `videos/pqbr_ep01_tomada.mp4` + `_capa.png` |

## Próximos passos – Por Que o Brasil?
1. Usuário escolher o **nome** e conferir o @ livre (sugestão: "Por Que o Brasil?", @porqueobrasil). Criar as contas (pode ser um canal novo, separado do de GTA).
2. Ouvir as amostras de voz e confirmar a faber (ou trocar).
3. Postar o EP01 (legendas prontas em `roteiros/porque-o-brasil.md`) e marcar conteúdo sintético se pedir.
4. Roteirizar e montar EP02 "pão francês" e EP03 "trem de passageiros". Meta inicial: 1 por dia.
5. Depois de ~10 Shorts: primeiro vídeo longo (8–12 min).

---

# Frente 3 – Vídeo longo estilo documentário (decidido em 02/12/2026)

**Referência:** canal **ChronosVerso** (@ChronosVerso). Em 02/12 tinha 13,7 mil inscritos e 26 vídeos em ~1 mês (1 vídeo longo por dia, de 12 a 26 min). Hits: Chernobyl 1,4 mi, Orcas 1,4 mi, Faroleiros 1,1 mi, Titanic 925 mil. Fórmula: "Por que é IMPOSSÍVEL explorar X" / "Por que você JAMAIS gostaria de encontrar X". Capa com imagem de IA escura e 2–3 palavras vermelhas em fonte serifada.

**Piloto:** "Por que o pior acidente radioativo do Brasil começou com um brilho azul?" (Césio-137, Goiânia 1987). Tudo feito no ambiente:
- Roteiro + prompts das cenas: `roteiros/longo-cesio137.json` (41 segmentos, 8 capítulos).
- `tools/longo_gen.py`: voz Piper faber por segmento + imagens **SD-Turbo rodando local na CPU** (768x432, 2 passos, ~15–40s por imagem). Licença Stability AI Community: uso comercial grátis abaixo de US$ 1M/ano, **precisa registrar** em stability.ai/community-license antes de monetizar.
- `tools/longo_build.py`: 1920x1080 24fps, Ken Burns + dissolve, cartelas de capítulo, trilha ambiente sintetizada com ducking, capa 1280x720 com fonte Playfair Black vermelha. Sem granulado (o arquivo ia pra 1 GB); crf 23 (~90 MB pra 7 min).
- Resultado: `videos/longo_cesio137.mp4` (6min45s) + `videos/longo_cesio137_capa.jpg`. **Não postado.**
- Cuidados: não gerar imagem de vítimas reais (a IA gerou uma criança na cena da Leide e foi trocada por boneca/cadeira vazia); não usar cenas fortes, pra evitar anúncio limitado.
- Fontes no work/: Anton.ttf, Playfair-Black.ttf (npm @fontsource, converter woff→ttf) e voz em work/voices/. O work/ não vai pro git.
- Pexels: o usuário vai gerar a chave em pexels.com/api e salvar em Network secrets (host api.pexels.com, header Authorization, **valor sem "Bearer"**).

## Próximos passos – vídeo longo
1. Usuário assistir o piloto e dar feedback (voz, ritmo, imagens, duração).
2. Decidir se vira canal próprio (nome) e a linha de temas (eventos/mistérios do Brasil × oceano/mistério igual ao ChronosVerso).
3. Se a voz Piper cansar no formato longo, usar ElevenLabs gravado pelo usuário (o script aceita trocar os .wav em work/<tema>/voz/).
4. Com a chave do Pexels funcionando, misturar vídeo real com IA pra reduzir o risco de "conteúdo inautêntico".

### Atualização 02/12 – Césio-137 v2 (versão profissional)
- Usuário não gostou da v1 (voz Piper ruim, pouco profissional, thumb parecida demais com a do ChronosVerso). Pediu vídeo com 10+ min.
- Roteiro expandido para 10 capítulos (`roteiros/longo-cesio137.json` / `-narracao.md`). **Narração gravada pelo usuário no ElevenLabs** (voz "Mentor", Multilingual v2). Ele colou o cabeçalho do arquivo junto, e a voz também leu os títulos dos capítulos: tudo isso foi cortado via Whisper (`work/cesio2/cuts.json`).
- **Pedido de usar trechos de vídeos de outros canais e TV: recusado** (direito autoral = Content ID/strike). No lugar, usei fotos reais com licença livre (IAEA CC BY 2.0, Mapillary CC BY-SA, Commons domínio público) com tarja "FOTO REAL" + crédito, além de infográficos animados (contador 112.800/249, memorial das 4 vítimas, curva de meia-vida, escala INES), cartelas de data em máquina de escrever, sound design (Geiger, máquina de escrever, impactos) e enquadramentos aberto/detalhe a cada ~6s.
- Capa nova com estilo próprio: "BRILHO MORTAL" em Anton branco/ciano com brilho e selo amarelo "GOIÂNIA, 1987".
- Arquivos: `videos/cesio137_v2.mp4` (11min11s, 2 passadas a 900k para caber em <100 MB no GitHub), `videos/cesio137_v2_capa.jpg`, descrição + créditos em `roteiros/longo-cesio137-descricao.md`. Script: `tools/build_cesio_v2.py`.
- Wikimedia limita muito (429): usar thumbs de tamanho padrão (1920/1280/960px) e pausas entre downloads. A Agência Brasil não tem banco de fotos do caso com licença livre.
- Próximo: feedback do usuário sobre a v2 → publicar → decidir nome/linha do canal.

### Atualização 02/12 – Césio-137 v3
- Referências enviadas pelo usuário: "O MAIOR DESASTRE NUCLEAR DO BRASIL" (Fatos Desconhecidos), "CASO CÉSIO-137: O 'CHERNOBYL' BRASILEIRO" (Brasil Paralelo) e "O brilho da morte: 30 anos do césio 137" (Geovane Ázara). Usam fotos de arquivo/TV, entrevistas e apresentador: **nada disso pode ser reutilizado** (direitos de terceiros). Absorvemos só a linguagem.
- v3 = v2 + tarjas de cinema (2.35:1) + grade azul-esverdeado + look de arquivo (sépia) nas cenas de 1987 + **mapas animados** (Brasil→Goiânia, Goiânia→Rio, Goiânia→Abadia; contornos do pacote npm world-atlas/Natural Earth, domínio público) + **trilha nova de piano e cordas** composta em MIDI (`tools/trilha_piano.py`, FluidSynth + FluidR3_GM, licença MIT), mais alta na abertura.
- O usuário odiou a trilha sintetizada antiga: **não usar mais as trilhas de senoide.**
- Arquivo: `videos/cesio137_v3.mp4` (11min11s, 98 MB) + `videos/cesio137_v3_capa.jpg`. Descrição/créditos: `roteiros/longo-cesio137-descricao.md` (acrescentar o crédito dos mapas: Natural Earth).
