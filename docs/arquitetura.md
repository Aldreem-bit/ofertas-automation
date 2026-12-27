# Arquitetura

## Fluxo

```
coleta curada → validação (desconto/preço/vendedor) → fila JSON
     → imagem com moldura (moldura.py) → postagem Telegram (bot)
                                       → postagem WhatsApp (assistida)
```

## Decisões

- **Fila em JSON, não banco**: volume baixo (dezenas de ofertas), inspeção
  manual fácil, zero infraestrutura. O estado de postagem fica em arquivo
  separado da fila, para nunca duplicar post.
- **Validação antes da fila**: oferta só entra com preço conferido na página
  do anúncio e link de afiliado individual gerado. Link de perfil não
  substitui link por produto.
- **Moldura gerada por código (Pillow)**: identidade consistente sem editor
  de imagem. Produto em destaque máximo, selo de desconto e preço — a imagem
  carrega a informação que decide o clique.
- **Regras anti-spam no código**: janela de horário, teto diário e intervalo
  mínimo vivem na fila, não na disciplina de quem posta.
- **WhatsApp sem automação não oficial**: a plataforma não oferece API de bot
  para grupos/comunidades de uso pessoal; bibliotecas não oficiais arriscam o
  número. A postagem é assistida, com texto e imagem prontos.
- **Segredos fora do código**: token do bot e credenciais só em variáveis de
  ambiente / `.env` local, nunca versionados.

## Lógica sazonal de curadoria

| Período | Foco |
|---|---|
| Dez–mar (verão) | Ar-condicionado, ventilador, climatizador, cadeira mesh, garrafa térmica |
| Jan–fev (volta ao trabalho/aulas) | Notebook, mochila, mesa, cadeira, monitor |
| Abr–ago (outono/inverno) | Aquecedor, luminária, conforto |
| Mai / ago / set / nov / dez | Datas comerciais: presentes de setup, ticket maior, cupons de campanha |

Núcleo permanente: monitores, cadeiras, mesas, suportes, teclado/mouse,
iluminação, organização e conectividade.
