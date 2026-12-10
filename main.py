import os
import re
from nicegui import ui


def formatar_brl(valor: float) -> str:
  numero = float(valor or 0.0)
  sinal = "-" if numero < 0 else ""
  absoluto = abs(numero)
  parte_inteira, parte_decimal = f"{absoluto:,.2f}".split(".")
  inteira_br = parte_inteira.replace(",", ".")
  return f"{sinal}R$ {inteira_br},{parte_decimal}"


def parsear_brl(texto: str, fallback: float = 0.0) -> float:
  if texto is None:
    return fallback
  limpo = str(texto).strip()
  if not limpo:
    return 0.0
  negativo = limpo.startswith("-") or ("(" in limpo and ")" in limpo)
  limpo = re.sub(r"[^\d,\.]", "", limpo)
  if not limpo:
    return 0.0

  if "," in limpo and "." in limpo:
    if limpo.rfind(",") > limpo.rfind("."):
      limpo = limpo.replace(".", "").replace(",", ".")
    else:
      limpo = limpo.replace(",", "")
  elif "," in limpo:
    limpo = limpo.replace(".", "").replace(",", ".")
  elif "." in limpo:
    # Se houver mais de um ponto, trata pontos como milhar
    if limpo.count(".") > 1:
      limpo = limpo.replace(".", "")

  try:
    val = float(limpo)
    return -abs(val) if negativo else val
  except ValueError:
    return fallback


def formatar_indice(numerador: float, denominador: float) -> str:
  if not denominador or denominador == 0:
    return "N/D"
  return f"{(numerador / denominador):.2f}"


def formatar_pct(parte: float, total: float) -> str:
  if not total or total == 0:
    return "0,00%"
  return f"{((parte / total) * 100):.2f}%".replace(".", ",")


class CampoMoedaBR:

  def __init__(self, label: str, valor_inicial: float):
    self.valor: float = float(valor_inicial or 0.0)
    self._callbacks: list = []
    self.input = ui.input(
        label=label,
        value=formatar_brl(self.valor),
    ).classes("w-full")
    self.input.on("change", self._ao_alterar)
    self.input.on("blur", self._ao_sair_foco)

  def _ao_alterar(self, _=None):
    novo = parsear_brl(self.input.value, fallback=self.valor)
    if novo != self.valor:
      self.valor = novo
      for cb in self._callbacks:
        cb()

  def _ao_sair_foco(self, _=None):
    self._ao_alterar()
    self.input.value = formatar_brl(self.valor)

  def on_change(self, callback):
    self._callbacks.append(callback)


def criar_campo_moeda(label: str, valor_inicial: float) -> CampoMoedaBR:
  return CampoMoedaBR(label=label, valor_inicial=valor_inicial)


def montar_aba_patrimonial():
  ui.label("Balanço Patrimonial (Anexo 14) — Liquidez e Solvência").classes(
      "text-h6 font-bold"
  )
  ui.label(
      "Análise do Ativo Circulante, Ativo Não Circulante, Liquidez Imediata, "
      "Liquidez Seca e Passivos (2025)."
  ).classes("text-caption text-grey-7 mb-2")

  with ui.row().classes("w-full gap-4 items-start"):
    with ui.column().classes("w-full md:w-1/2 gap-2"):
      ui.label("Ativo Circulante e Financeiro").classes(
          "font-bold text-primary"
      )
      caixa_equiv = criar_campo_moeda(
          "Caixa e Equivalentes de Caixa (R$)", 64574015.35
      )
      aplic_curto = criar_campo_moeda(
          "Aplicações Temporárias a Curto Prazo (R$)", 397006389.53
      )
      creditos_curto = criar_campo_moeda(
          "Créditos a Curto Prazo (R$)", 3704042.02
      )
      estoques = criar_campo_moeda("Estoques (R$)", 3937020.92)
      ativo_circ = criar_campo_moeda(
          "Ativo Circulante Total (R$)", 469221467.82
      )
      ativo_fin = criar_campo_moeda("Ativo Financeiro (R$)", 390570435.23)

      ui.label("Ativo Não Circulante").classes("font-bold text-primary mt-2")
      realizavel_lp = criar_campo_moeda(
          "Realizável a Longo Prazo (R$)", 424029345.11
      )
      imobilizado = criar_campo_moeda("Imobilizado (R$)", 498219157.38)
      intangivel = criar_campo_moeda("Intangível (R$)", 0.0)
      ativo_nao_circ = criar_campo_moeda(
          "Ativo Não Circulante Total (R$)", 922248502.49
      )

    with ui.column().classes("w-full md:w-1/2 gap-2"):
      ui.label("Passivo Circulante, Financeiro e Longo Prazo").classes(
          "font-bold text-primary"
      )
      passivo_circ = criar_campo_moeda(
          "Passivo Circulante Total (R$)", 56878816.11
      )
      obrig_trab_prev = criar_campo_moeda(
          "Obrigações Trabalhistas / Previdenciárias CP (R$)", 47443429.07
      )
      fornec_curto = criar_campo_moeda(
          "Fornecedores e Contas a Pagar CP (R$)", 4793564.21
      )
      passivo_nao_circ = criar_campo_moeda(
          "Passivo Não Circulante Total (R$)", 1240324843.07
      )
      provisoes_lp = criar_campo_moeda(
          "Provisões a Longo Prazo (R$)", 1206329197.02
      )
      passivo_fin = criar_campo_moeda("Passivo Financeiro (R$)", 58383080.15)

  card_indices = ui.card().classes("w-full mt-4 bg-grey-1")
  with card_indices:
    ui.label("Índices e Diagnóstico Patrimonial").classes(
        "font-bold text-subtitle1"
    )
    lbl_liq_imediata = ui.label().classes("font-bold")
    lbl_liq_seca = ui.label().classes("font-bold")
    lbl_liq_corrente = ui.label().classes("font-bold")
    lbl_cob_fin = ui.label()
    lbl_peso_trab = ui.label()
    lbl_anc_resumo = ui.label().classes("font-bold mt-2")
    lbl_anc_detalhe = ui.label()
    lbl_anc_vs_pnc = ui.label()
    lbl_alerta_pat = ui.label().classes("font-bold mt-2 text-red-700")

  def recalcular_patrimonial(_=None):
    cx = caixa_equiv.valor
    ac = ativo_circ.valor
    est = estoques.valor
    pc = passivo_circ.valor
    af = ativo_fin.valor
    pf = passivo_fin.valor
    trab = obrig_trab_prev.valor

    rlp = realizavel_lp.valor
    imo = imobilizado.valor
    intang = intangivel.valor
    anc = ativo_nao_circ.valor
    pnc = passivo_nao_circ.valor

    liq_imed = formatar_indice(cx, pc)
    liq_seca = formatar_indice(ac - est, pc)
    liq_corr = formatar_indice(ac, pc)

    lbl_liq_imediata.text = (
        f"Liquidez Imediata (Caixa e Equiv. {formatar_brl(cx)} / Passivo "
        f"Circulante {formatar_brl(pc)}): {liq_imed}"
    )
    lbl_liq_seca.text = (
        f"Liquidez Seca ((Ativo Circulante {formatar_brl(ac)} - Estoques "
        f"{formatar_brl(est)}) / Passivo Circulante {formatar_brl(pc)}): "
        f"{liq_seca}"
    )
    lbl_liq_corrente.text = (
        f"Liquidez Corrente (Ativo Circulante {formatar_brl(ac)} / Passivo "
        f"Circulante {formatar_brl(pc)}): {liq_corr}"
    )
    lbl_cob_fin.text = (
        f"Cobertura Financeira (Ativo Financeiro {formatar_brl(af)} / "
        f"Passivo Financeiro {formatar_brl(pf)}): "
        f"{formatar_indice(af, pf)} | Saldo: {formatar_brl(af - pf)}"
    )
    lbl_peso_trab.text = (
        f"Obrigações Trabalhistas/Previdenciárias CP ({formatar_brl(trab)}) "
        f"sobre Passivo Circulante ({formatar_brl(pc)}): "
        f"{formatar_pct(trab, pc)}"
    )

    lbl_anc_resumo.text = (
        f"Ativo Não Circulante Total: {formatar_brl(anc)}"
    )
    lbl_anc_detalhe.text = (
        f"Realizável a Longo Prazo: {formatar_brl(rlp)} "
        f"({formatar_pct(rlp, anc)}) | Imobilizado: {formatar_brl(imo)} "
        f"({formatar_pct(imo, anc)}) | Intangível: {formatar_brl(intang)} "
        f"({formatar_pct(intang, anc)})"
    )
    lbl_anc_vs_pnc.text = (
        f"Ativo Não Circulante ({formatar_brl(anc)}) vs. Passivo Não "
        f"Circulante ({formatar_brl(pnc)}): Diferença de "
        f"{formatar_brl(anc - pnc)}"
    )

    alertas = []
    if pc > 0 and (cx / pc) < 1.0:
      alertas.append("Liquidez Imediata abaixo de 1,00.")
    if pc > 0 and ((ac - est) / pc) < 1.0:
      alertas.append("Liquidez Seca abaixo de 1,00.")
    if pc > 0 and (trab / pc) > 0.50:
      alertas.append(
          "Obrigações trabalhistas/previdenciárias superam 50% do Passivo "
          "Circulante."
      )
    if anc > 0 and (rlp / anc) > 0.40:
      alertas.append(
          f"Realizável a Longo Prazo ({formatar_brl(rlp)}) supera 40% do "
          "Ativo Não Circulante — revisar recuperabilidade."
      )
    if (anc - pnc) < 0:
      alertas.append(
          f"Passivo Não Circulante supera o Ativo Não Circulante em "
          f"{formatar_brl(pnc - anc)}."
      )

    if alertas:
      lbl_alerta_pat.text = "Alertas Patrimoniais: " + " | ".join(alertas)
      lbl_alerta_pat.classes(
          replace="font-bold mt-2 p-2 rounded bg-red-1 text-red-700"
      )
    else:
      lbl_alerta_pat.text = (
          "Controle Interno: indicadores dentro das faixas de referência."
      )
      lbl_alerta_pat.classes(replace="font-bold mt-2 text-positive")

  for campo in (
      caixa_equiv,
      aplic_curto,
      creditos_curto,
      estoques,
      ativo_circ,
      ativo_fin,
      realizavel_lp,
      imobilizado,
      intangivel,
      ativo_nao_circ,
      passivo_circ,
      obrig_trab_prev,
      fornec_curto,
      passivo_nao_circ,
      provisoes_lp,
      passivo_fin,
  ):
    campo.on_change(recalcular_patrimonial)

  recalcular_patrimonial()


@ui.page("/")
def pagina_patrimonial():
  ui.label(
      "Controle Interno — Balanço Patrimonial (Francisco Morato)"
  ).classes("text-h5 font-bold")
  montar_aba_patrimonial()


ui.run(
    host="0.0.0.0",
    port=int(os.environ.get("PORT", 8080)),
    reload=False,
    show=False,
)
