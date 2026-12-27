"""Modelo de uma oferta e formatação da postagem (pt-BR, tom direto)."""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field


def escapar_markdown(texto: str) -> str:
    """Escapa o Markdown legado do Telegram (título/cupom com _ * ` [)."""
    for caractere in ("\\", "_", "*", "`", "["):
        texto = texto.replace(caractere, "\\" + caractere)
    return texto


def formatar_brl(valor: float) -> str:
    texto = f"{valor:,.2f}"  # 1,234.56
    texto = texto.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"


@dataclass
class Oferta:
    titulo: str
    preco: float
    url_produto: str  # URL pública do anúncio/produto no Mercado Livre
    preco_original: float | None = None
    cupom: str | None = None
    imagem_url: str | None = None
    categoria: str = "home office"
    # Link de afiliado GERADO no painel (Gerador de Links). Nunca montar
    # parâmetro de afiliado na mão: só entra aqui o link que o painel gerou.
    link_afiliado: str | None = None
    fonte: str = ""
    extras: dict = field(default_factory=dict)

    @property
    def desconto_percent(self) -> float | None:
        if self.preco_original and self.preco_original > self.preco > 0:
            return (1 - self.preco / self.preco_original) * 100
        return None

    @property
    def chave_dedup(self) -> str:
        base = f"{self.url_produto.strip().lower()}|{self.preco:.2f}"
        return hashlib.sha256(base.encode()).hexdigest()

    @property
    def link_para_postar(self) -> str:
        # Sem link de afiliado gerado, posta o link do produto apenas em modo
        # de teste; em produção a fila segura a oferta (ver fila.py).
        return self.link_afiliado or self.url_produto

    def formatar_postagem(self) -> str:
        linhas = [f"🖥️ {escapar_markdown(self.titulo.strip())}", ""]
        desconto = self.desconto_percent
        if self.preco_original and desconto:
            linhas.append(
                f"De {formatar_brl(self.preco_original)} por "
                f"*{formatar_brl(self.preco)}* (-{desconto:.0f}%)"
            )
        else:
            linhas.append(f"Por *{formatar_brl(self.preco)}*")
        if self.cupom:
            linhas.append(f"🎟️ Cupom: `{escapar_markdown(self.cupom)}`")
        linhas.append("")
        linhas.append(f"👉 {self.link_para_postar}")
        linhas.append("")
        linhas.append("_Preço e cupom podem mudar na loja. Link de afiliado._")
        return "\n".join(linhas)
