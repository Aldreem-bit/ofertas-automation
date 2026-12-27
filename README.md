# ofertas-automation — automação de grupo/canal de ofertas

Estrutura e lógica de um grupo/canal de ofertas genérico (Telegram + WhatsApp),
alimentado por links de afiliado do Mercado Livre. Este repositório mostra a
**arquitetura e o código** do projeto — sem tokens, sem fila de ofertas, sem
links reais e sem dados de operação.

## O problema

Canais de ofertas vivem de volume e consistência, mas postar manualmente
consome horas e quebra o ritmo. A solução aqui separa o trabalho em três
camadas:

1. **Coleta curada** — ofertas entram numa fila estruturada (JSON) só depois de
   validação: desconto real ≥ 15%, preço conferido na página do anúncio,
   vendedor confiável, sem compra internacional com taxa escondida.
2. **Identidade visual automática** — toda oferta vira uma imagem com moldura
   gerada por código (`src/moldura.py`): produto em destaque, selo com o % de
   desconto e preço. Nada de foto crua nem prévia de link.
3. **Postagem com regras** — janela de horário (08h–21h), teto diário e
   intervalo mínimo entre posts, para o canal não virar spam.

## Lógica sazonal

A curadoria segue o calendário brasileiro: verão pede ventilação e conforto
térmico; janeiro/fevereiro, volta ao trabalho e às aulas; datas comerciais
(Mães, Pais, Black Friday, Natal) pedem ticket maior em promoção real. A cada
coleta, 1–2 ofertas sazonais acompanham o núcleo do nicho (ex.: monitores,
cadeiras, mesas, suportes, teclado/mouse, iluminação, conectividade).

## Estrutura

```
src/
  main.py            # CLI: coletar, importar, fila, postar, exportar
  moldura.py         # gera a imagem da oferta com identidade visual
  bot_ofertas/
    config.py        # configuração via variáveis de ambiente
    modelos.py       # modelo de dados da oferta
    fila.py          # fila de postagem com regras de janela/limites
    coleta_ml.py     # coleta (API oficial / importação manual)
    telegram.py      # postagem no canal do Telegram
    whatsapp.py      # exportação de textos para o WhatsApp
docs/
  arquitetura.md     # decisões e fluxo completo
examples/
  oferta-exemplo.json
  postagem-exemplo.md
```

## Configuração

Segredos ficam fora do repositório, em variáveis de ambiente:

```bash
TELEGRAM_BOT_TOKEN=...        # token do bot (BotFather)
TELEGRAM_CHANNEL_ID=@seucanal
ML_ACCESS_TOKEN=...           # opcional, API oficial do Mercado Livre
AFFILIATE_PROFILE_URL=https://www.mercadolivre.com.br/social/SEU_PERFIL
```

## Uso

```bash
python3 src/main.py fila       # lista a fila e os status
python3 src/main.py importar   # importa ofertas validadas para a fila
python3 src/main.py postar     # posta a próxima oferta pronta (respeita janela)
python3 src/moldura.py foto.jpg saida.jpg --desconto 23 --preco "R$ 538,51"
```

## Regras de operação (resumo)

- Desconto mínimo de 15% sobre preço "de" não inflado, ou cupom real.
- Preço sempre conferido na página do anúncio antes de entrar na fila.
- Toda postagem com imagem em moldura: produto, % de desconto e preço.
- Janela 08h–21h, máximo de 8 posts/dia, 90 min entre posts.
- Sem automação não oficial no WhatsApp (risco de banimento): postagem assistida.
