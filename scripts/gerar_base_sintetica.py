from pathlib import Path
import random
import pandas as pd

SEED = 42
random.seed(SEED)

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

COMPETENCIAS = ["2026-09", "2026-10", "2026-11", "2026-12"]
ESCRITORIOS = ["Banca Alpha", "Banca Beta", "Banca Gama", "Banca Delta"]
AREAS = ["Trabalhista", "Cível", "Consumidor"]
PROGNOS_PESOS = [("Provável", 0.45), ("Possível", 0.35), ("Remota", 0.20)]


def escolher_prognostico() -> str:
    r = random.random()
    acum = 0.0
    for rotulo, peso in PROGNOS_PESOS:
        acum += peso
        if r <= acum:
            return rotulo
    return "Remota"


def gerar_bases(n_processos: int = 120) -> None:
    processos = [f"500{i:04d}1220258260001" for i in range(1, n_processos + 1)]
    snapshot_rows = []
    contabil_rows = []
    mov_rows = []

    for idx, cnj in enumerate(processos, start=1):
        area = AREAS[idx % len(AREAS)]
        escritorio = ESCRITORIOS[idx % len(ESCRITORIOS)]
        valor_causa = round(random.uniform(18000, 260000), 2)
        prog_base = escolher_prognostico()

        for comp in COMPETENCIAS:
            fator_prog = {"Provável": 0.65, "Possível": 0.0, "Remota": 0.0}[prog_base]
            provisao_jur = round(valor_causa * fator_prog * random.uniform(0.92, 1.08), 2)
            provisao_cont = provisao_jur

            # Anomalia 1: defasagem de cut-off no último mês (jurídico x contábil)
            if comp == "2026-12" and idx % 15 == 0:
                provisao_cont = round(provisao_jur * 0.75, 2)

            # Anomalia 2: provável com provisão zerada para fila de exceção
            if comp == "2026-11" and idx % 23 == 0:
                prog_ex = "Provável"
                provisao_jur = 0.0
            else:
                prog_ex = prog_base

            snapshot_rows.append(
                {
                    "competencia": comp,
                    "cnj": cnj,
                    "area_direito": area,
                    "escritorio": escritorio,
                    "valor_causa": valor_causa,
                    "prognostico": prog_ex,
                    "status_processo": "Ativo",
                    "provisao_juridica": provisao_jur,
                }
            )

            contabil_rows.append(
                {
                    "competencia": comp,
                    "cnj": cnj,
                    "conta_contabil": "214010-Provisao-Contingencias",
                    "centro_custo": f"CC-{100 + (idx % 6)}",
                    "saldo_contabil": provisao_cont,
                }
            )

        # Movimentações / acordos / pagamentos com anomalias documentadas
        if idx % 5 == 0:
            valor_acordo = round(valor_causa * random.uniform(0.25, 0.55), 2)
            # Anomalia 3: pagamento sem baixa no módulo jurídico
            status_jur = "Baixado no Jurídico" if idx % 10 != 0 else "Ativo"
            mov_rows.append(
                {
                    "data_evento": "2026-11-20",
                    "competencia": "2026-11",
                    "cnj": cnj,
                    "tipo_evento": "Acordo / Pagamento",
                    "valor_pago": valor_acordo,
                    "status_juridico_pos_evento": status_jur,
                }
            )

    # Anomalia 4: duplicidade de CNJ no snapshot
    if snapshot_rows:
        snapshot_rows.append(snapshot_rows[0].copy())

    pd.DataFrame(snapshot_rows).to_csv(RAW_DIR / "snapshot_carteira.csv", index=False)
    pd.DataFrame(contabil_rows).to_csv(RAW_DIR / "razao_contabil_provisoes.csv", index=False)
    pd.DataFrame(mov_rows).to_csv(RAW_DIR / "movimentacoes_acordos.csv", index=False)
    print(f"CSVs gerados com sucesso em: {RAW_DIR}")


if __name__ == "__main__":
    gerar_bases()