"""Fila de ofertas em SQLite: deduplicação, aprovação e agendamento espaçado."""
from __future__ import annotations

import json
import sqlite3
from dataclasses import asdict
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from .config import Config
from .modelos import Oferta

SCHEMA = """
CREATE TABLE IF NOT EXISTS ofertas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    chave_dedup TEXT UNIQUE NOT NULL,
    dados_json TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pendente',
    -- pendente | aguardando_link | pronta | postada | descartada
    criada_em TEXT NOT NULL,
    postada_em TEXT
);
"""


class Fila:
    def __init__(self, config: Config):
        self.config = config
        # Caminho relativo é ancorado na raiz do projeto (não no cwd),
        # para o cron funcionar de qualquer diretório.
        db_path = Path(config.db_path)
        if not db_path.is_absolute():
            db_path = Path(__file__).resolve().parent.parent / db_path
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(db_path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)

    def _agora(self) -> datetime:
        return datetime.now(ZoneInfo(self.config.timezone))

    def adicionar(self, oferta: Oferta) -> bool:
        """Insere se for nova e passar no filtro de desconto real/cupom.

        Retorna True se entrou na fila. Oferta sem link de afiliado gerado
        fica como 'aguardando_link' e NÃO é postada até o link ser anexado.
        """
        if oferta.preco <= 0 or not oferta.titulo.strip() \
                or not oferta.url_produto.strip():
            return False
        desconto = oferta.desconto_percent or 0
        if desconto < self.config.min_discount_percent and not oferta.cupom:
            return False
        status = "pronta" if oferta.link_afiliado else "aguardando_link"
        try:
            self.db.execute(
                "INSERT INTO ofertas (chave_dedup, dados_json, status, criada_em)"
                " VALUES (?, ?, ?, ?)",
                (
                    oferta.chave_dedup,
                    json.dumps(asdict(oferta), ensure_ascii=False),
                    status,
                    self._agora().isoformat(),
                ),
            )
            self.db.commit()
            return True
        except sqlite3.IntegrityError:
            return False  # duplicada (mesmo produto + mesmo preço)

    def anexar_link_afiliado(self, oferta_id: int, link_afiliado: str) -> None:
        if not link_afiliado.startswith(("http://", "https://")):
            raise ValueError("link de afiliado precisa ser uma URL http(s)")
        row = self.db.execute(
            "SELECT dados_json, status FROM ofertas WHERE id = ?", (oferta_id,)
        ).fetchone()
        if not row:
            raise ValueError(f"oferta {oferta_id} não encontrada")
        if row["status"] in ("postada", "descartada"):
            raise ValueError(
                f"oferta {oferta_id} está '{row['status']}' e não volta à fila"
            )
        dados = json.loads(row["dados_json"])
        dados["link_afiliado"] = link_afiliado
        self.db.execute(
            "UPDATE ofertas SET dados_json = ?, status = 'pronta' WHERE id = ?",
            (json.dumps(dados, ensure_ascii=False), oferta_id),
        )
        self.db.commit()

    def listar(self, status: str | None = None) -> list[tuple[int, str, Oferta]]:
        query = "SELECT id, status, dados_json FROM ofertas"
        params: tuple = ()
        if status:
            query += " WHERE status = ?"
            params = (status,)
        query += " ORDER BY id"
        return [
            (r["id"], r["status"], Oferta(**json.loads(r["dados_json"])))
            for r in self.db.execute(query, params)
        ]

    def _postadas_hoje(self) -> int:
        hoje = self._agora().date().isoformat()
        row = self.db.execute(
            "SELECT COUNT(*) AS n FROM ofertas WHERE status = 'postada'"
            " AND substr(postada_em, 1, 10) = ?",
            (hoje,),
        ).fetchone()
        return row["n"]

    def _ultima_postagem(self) -> datetime | None:
        row = self.db.execute(
            "SELECT MAX(postada_em) AS t FROM ofertas WHERE status = 'postada'"
        ).fetchone()
        return datetime.fromisoformat(row["t"]) if row["t"] else None

    def proxima_para_postar(self) -> tuple[int, Oferta] | None:
        """Próxima oferta 'pronta', respeitando janela e espaçamento."""
        agora = self._agora()
        if not (self.config.post_start_hour <= agora.hour < self.config.post_end_hour):
            return None
        if self._postadas_hoje() >= self.config.max_posts_per_day:
            return None
        ultima = self._ultima_postagem()
        if ultima and agora - ultima < timedelta(
            minutes=self.config.min_interval_minutes
        ):
            return None
        prontas = self.listar(status="pronta")
        if not prontas:
            return None
        oferta_id, _, oferta = prontas[0]
        return oferta_id, oferta

    def marcar_postada(self, oferta_id: int) -> None:
        self.db.execute(
            "UPDATE ofertas SET status = 'postada', postada_em = ? WHERE id = ?",
            (self._agora().isoformat(), oferta_id),
        )
        self.db.commit()
