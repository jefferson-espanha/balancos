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


def montar_aba_orcamentario():
  ui.label("Balanço Orçamentário (Anexo 12) — Controle Interno").classes(
      "text-h6 font-bold"
  )
  ui.label(
      "Valores de referência consolidados (2025) em padrão monetário — editáveis "
      "para simulação."
  ).classes("text-caption text-grey-7 mb-2")

  with ui.row().classes("w-full gap-4 items-start"):
    with ui.column().classes("w-full md:w-1/2 gap-2"):
      ui.label("Receitas Orçamentárias").classes("font-bold text-primary")
      rec_prev_atual = criar_campo_moeda(
          "Previsão Atualizada Total (R$)", 705951835.26
      )
      rec_realizada = criar_campo_moeda(
          "Receitas Realizadas Total (R$)", 705345828.39
      )
      rec_corrente_prev = criar_campo_moeda(
          "Receitas Correntes — Previsão Atualizada (R$)", 675791873.29
      )
      rec_corrente_real = criar_campo_moeda(
          "Receitas Correntes — Realizadas (R$)", 675396194.75
      )
      rec_capital_prev = criar_campo_moeda(
          "Receitas de Capital — Previsão Atualizada (R$)", 30159961.97
      )
      rec_capital_real = criar_campo_moeda(
          "Receitas de Capital — Realizadas (R$)", 29949633.64
      )

    with ui.column().classes("w-full md:w-1/2 gap-2"):
      ui.label("Despesas Orçamentárias").classes("font-bold text-primary")
      desp_dot_atual = criar_campo_moeda(
          "Dotação Atualizada Total (R$)", 830210654.49
      )
      desp_empenhada = criar_campo_moeda(
          "Despesas Empenhadas Total (R$)", 700715166.33
      )
      desp_liquidada = criar_campo_moeda(
          "Despesas Liquidadas Total (R$)", 651893482.60
      )
      desp_paga = criar_campo_moeda(
          "Despesas Pagas Total (R$)", 645757002.57
      )
      invest_dot_atual = criar_campo_moeda(
          "Investimentos — Dotação Atualizada (R$)", 144960001.98
      )
      invest_empenhado = criar_campo_moeda(
          "Investimentos — Empenhados (R$)", 64100025.50
      )

  card_indicadores = ui.card().classes("w-full mt-4 bg-grey-1")
  with card_indicadores:
    ui.label("Indicadores e Alertas — Balanço Orçamentário").classes(
        "font-bold text-subtitle1"
    )
    lbl_exec_rec = ui.label()
    lbl_exec_emp = ui.label()
    lbl_exec_liq = ui.label()
    lbl_exec_pag = ui.label()
    lbl_exec_inv = ui.label()
    lbl_alerta_orc = ui.label().classes("font-bold mt-2 text-red-700")

  def recalcular_orcamentario(_=None):
    rp = rec_prev_atual.valor
    rr = rec_realizada.valor
    da = desp_dot_atual.valor
    de = desp_empenhada.valor
    dl = desp_liquidada.valor
    dp = desp_paga.valor
    id_val = invest_dot_atual.valor
    ie_val = invest_empenhado.valor

    lbl_exec_rec.text = (
        f"Realização da Receita ({formatar_brl(rr)}) vs. Previsão Atualizada "
        f"({formatar_brl(rp)}): {formatar_pct(rr, rp)} | Saldo: "
        f"{formatar_brl(rr - rp)}"
    )
    lbl_exec_emp.text = (
        f"Empenho ({formatar_brl(de)}) vs. Dotação Atualizada "
        f"({formatar_brl(da)}): {formatar_pct(de, da)} | Saldo de Dotação: "
        f"{formatar_brl(da - de)}"
    )
    lbl_exec_liq.text = (
        f"Liquidação ({formatar_brl(dl)}) vs. Empenhado ({formatar_brl(de)}): "
        f"{formatar_pct(dl, de)} | Empenhado a Liquidar: "
        f"{formatar_brl(de - dl)}"
    )
    lbl_exec_pag.text = (
        f"Pagamento ({formatar_brl(dp)}) vs. Liquidado ({formatar_brl(dl)}): "
        f"{formatar_pct(dp, dl)} | Liquidado a Pagar: "
        f"{formatar_brl(dl - dp)}"
    )
    lbl_exec_inv.text = (
        f"Execução de Investimentos ({formatar_brl(ie_val)} / "
        f"{formatar_brl(id_val)}): {formatar_pct(ie_val, id_val)}"
    )

    alertas = []
    if rp > 0 and (rr / rp) < 0.90:
      alertas.append(
          f"Realização da receita abaixo de 90% da previsão (déficit de "
          f"{formatar_brl(rp - rr)})."
      )
    if id_val > 0 and (ie_val / id_val) < 0.50:
      alertas.append(
          f"Execução de investimentos abaixo de 50% da dotação (saldo não "
          f"empenhado de {formatar_brl(id_val - ie_val)})."
      )
    if (de - dl) > 0:
      alertas.append(
          f"Há {formatar_brl(de - dl)} empenhados ainda não liquidados."
      )

    if alertas:
      lbl_alerta_orc.text = "Alertas de Controle Interno: " + " | ".join(
          alertas
      )
      lbl_alerta_orc.classes(
          replace="font-bold mt-2 p-2 rounded bg-red-1 text-red-700"
      )
    else:
      lbl_alerta_orc.text = (
          "Controle Interno: execução dentro das faixas de referência."
      )
      lbl_alerta_orc.classes(replace="font-bold mt-2 text-positive")

  for campo in (
      rec_prev_atual,
      rec_realizada,
      rec_corrente_prev,
      rec_corrente_real,
      rec_capital_prev,
      rec_capital_real,
      desp_dot_atual,
      desp_empenhada,
      desp_liquidada,
      desp_paga,
      invest_dot_atual,
      invest_empenhado,
  ):
    campo.on_change(recalcular_orcamentario)

  recalcular_orcamentario()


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


def montar_aba_financeiro():
  ui.label(
      "Balanço Financeiro (Anexo 13) — Disponibilidades e Extraorçamentário"
  ).classes("text-h6 font-bold")
  ui.label(
      "Acompanhamento de disponibilidades, receitas vinculadas e "
      "movimentações extraorçamentárias (2025)."
  ).classes("text-caption text-grey-7 mb-2")

  with ui.row().classes("w-full gap-4 items-start"):
    with ui.column().classes("w-full md:w-1/2 gap-2"):
      ui.label("Ingressos e Saldo Inicial").classes("font-bold text-primary")
      rec_ord = criar_campo_moeda(
          "Receita Orçamentária — Ordinária (R$)", 351477890.30
      )
      rec_vinc = criar_campo_moeda(
          "Receita Orçamentária — Vinculada (R$)", 397938445.85
      )
      deducoes_rec = criar_campo_moeda(
          "(-) Deduções da Receita Orçamentária (R$)", -44070507.76
      )
      transf_rec = criar_campo_moeda(
          "Transferências Financeiras Recebidas (R$)", 101319123.36
      )
      rec_extra = criar_campo_moeda(
          "Recebimentos Extraorçamentários Total (R$)", 881104203.42
      )
      saldo_inicial = criar_campo_moeda(
          "Saldo em Espécie — Exercício Anterior (R$)", 400626617.00
      )

    with ui.column().classes("w-full md:w-1/2 gap-2"):
      ui.label("Dispêndios e Saldo Final").classes("font-bold text-primary")
      desp_ord = criar_campo_moeda(
          "Despesa Orçamentária — Ordinária (R$)", 174115653.75
      )
      desp_vinc = criar_campo_moeda(
          "Despesa Orçamentária — Vinculada (R$)", 526599512.58
      )
      transf_conc = criar_campo_moeda(
          "Transferências Financeiras Concedidas (R$)", 103636559.83
      )
      pag_extra = criar_campo_moeda(
          "Pagamentos Extraorçamentários Total (R$)", 822463641.13
      )
      saldo_final = criar_campo_moeda(
          "Saldo em Espécie — Exercício Seguinte (R$)", 461580404.88
      )

  card_fin = ui.card().classes("w-full mt-4 bg-grey-1")
  with card_fin:
    ui.label("Indicadores — Balanço Financeiro").classes(
        "font-bold text-subtitle1"
    )
    lbl_var_caixa = ui.label().classes("font-bold")
    lbl_vinc_ratio = ui.label()
    lbl_extra_saldo = ui.label()
    lbl_alerta_fin = ui.label().classes("font-bold mt-2 text-red-700")

  def recalcular_financeiro(_=None):
    si = saldo_inicial.valor
    sf = saldo_final.valor
    rv = rec_vinc.valor
    dv = desp_vinc.valor
    re_val = rec_extra.valor
    pe_val = pag_extra.valor

    var_caixa = sf - si
    lbl_var_caixa.text = (
        f"Variação do Saldo em Espécie: {formatar_brl(var_caixa)} "
        f"({formatar_pct(var_caixa, si)} sobre o saldo inicial de "
        f"{formatar_brl(si)})"
    )
    lbl_vinc_ratio.text = (
        f"Receita Vinculada ({formatar_brl(rv)}) vs. Despesa Vinculada "
        f"({formatar_brl(dv)}) — Diferença: {formatar_brl(rv - dv)}"
    )
    lbl_extra_saldo.text = (
        f"Movimentação Extraorçamentária: Recebimentos {formatar_brl(re_val)} "
        f"vs. Pagamentos {formatar_brl(pe_val)} "
        f"(Saldo: {formatar_brl(re_val - pe_val)})"
    )

    alertas = []
    if var_caixa < 0:
      alertas.append(
          f"Redução do saldo em espécie de {formatar_brl(abs(var_caixa))} no "
          "encerramento do exercício."
      )
    if (rv - dv) < 0:
      alertas.append(
          f"Despesas vinculadas superaram receitas vinculadas em "
          f"{formatar_brl(dv - rv)}."
      )
    if abs(re_val - pe_val) > 50000000:
      alertas.append(
          f"Diferença elevada na movimentação extraorçamentária "
          f"({formatar_brl(abs(re_val - pe_val))}); revisar conciliação de "
          "depósitos/restos a pagar."
      )

    if alertas:
      lbl_alerta_fin.text = "Alertas Financeiros: " + " | ".join(alertas)
      lbl_alerta_fin.classes(
          replace="font-bold mt-2 p-2 rounded bg-red-1 text-red-700"
      )
    else:
      lbl_alerta_fin.text = (
          "Controle Interno: variação positiva de disponibilidades no período."
      )
      lbl_alerta_fin.classes(replace="font-bold mt-2 text-positive")

  for campo in (
      rec_ord,
      rec_vinc,
      deducoes_rec,
      transf_rec,
      rec_extra,
      saldo_inicial,
      desp_ord,
      desp_vinc,
      transf_conc,
      pag_extra,
      saldo_final,
  ):
    campo.on_change(recalcular_financeiro)

  recalcular_financeiro()


def montar_aba_variacoes_patrimoniais():
  ui.label(
      "Variações Patrimoniais (Anexo 15) — VPA, VPD e Resultado Patrimonial"
  ).classes("text-h6 font-bold")
  ui.label(
      "Análise das Variações Patrimoniais Aumentativas e Diminutivas "
      "consolidadas de 2025 em padrão monetário."
  ).classes("text-caption text-grey-7 mb-2")

  with ui.row().classes("w-full gap-4 items-start"):
    with ui.column().classes("w-full md:w-1/2 gap-2"):
      ui.label("Variações Patrimoniais Aumentativas (VPA)").classes(
          "font-bold text-primary"
      )
      vpa_trib = criar_campo_moeda(
          "Impostos, Taxas e Contrib. de Melhoria (R$)", 84608877.68
      )
      vpa_contrib = criar_campo_moeda("Contribuições (R$)", 27707582.07)
      vpa_transf = criar_campo_moeda(
          "Transferências e Delegações Recebidas (R$)", 568156437.97
      )
      vpa_ganhos_ativos = criar_campo_moeda(
          "Valorização e Ganhos com Ativos (R$)", 54034960.20
      )
      vpa_reavaliacao = criar_campo_moeda(
          "Reavaliação de Ativos (R$)", 53681087.91
      )
      vpa_fin = criar_campo_moeda("VPA Financeiras (R$)", 12099062.56)
      vpa_outras = criar_campo_moeda(
          "Outras Variações Patrimoniais Aumentativas (R$)", 576265489.44
      )
      vpa_total = criar_campo_moeda(
          "Total das Variações Patrimoniais Aumentativas (R$)", 1323218759.17
      )

    with ui.column().classes("w-full md:w-1/2 gap-2"):
      ui.label("Variações Patrimoniais Diminutivas (VPD)").classes(
          "font-bold text-primary"
      )
      vpd_pessoal = criar_campo_moeda(
          "Pessoal e Encargos (R$)", 265427949.59
      )
      vpd_benef = criar_campo_moeda(
          "Benefícios Previdenciários e Assistenciais (R$)", 60564734.97
      )
      vpd_uso_bens = criar_campo_moeda(
          "Uso de Bens, Serviços e Consumo de Capital Fixo (R$)", 227053751.45
      )
      vpd_depreciacao = criar_campo_moeda(
          "Depreciação, Amortização e Exaustão (R$)", 5888714.33
      )
      vpd_transf = criar_campo_moeda(
          "Transferências e Delegações Concedidas (R$)", 101176386.01
      )
      vpd_perdas_ativos = criar_campo_moeda(
          "Desvalorização e Perdas de Ativos (R$)", 17981532.16
      )
      vpd_outras = criar_campo_moeda(
          "Outras Variações Patrimoniais Diminutivas (R$)", 602725018.97
      )
      vpd_provisoes = criar_campo_moeda(
          "VPD de Constituição de Provisões (R$)", 592696219.58
      )
      vpd_total = criar_campo_moeda(
          "Total das Variações Patrimoniais Diminutivas (R$)", 1285367177.04
      )

  card_vp = ui.card().classes("w-full mt-4 bg-grey-1")
  with card_vp:
    ui.label("Indicadores e Alertas — Variações Patrimoniais").classes(
        "font-bold text-subtitle1"
    )
    lbl_res_pat = ui.label().classes("font-bold")
    lbl_vpa_composicao = ui.label()
    lbl_vpd_composicao = ui.label()
    lbl_alerta_vp = ui.label().classes("font-bold mt-2 text-red-700")

  def recalcular_vp(_=None):
    vpa_t = vpa_total.valor
    vpd_t = vpd_total.valor
    resultado = vpa_t - vpd_t

    t_rec = vpa_transf.valor
    reav = vpa_reavaliacao.valor
    pess = vpd_pessoal.valor
    prev = vpd_benef.valor
    prov = vpd_provisoes.valor
    dep = vpd_depreciacao.valor
    _ = vpa_trib.valor
    _ = vpa_contrib.valor
    _ = vpa_ganhos_ativos.valor
    _ = vpa_fin.valor
    _ = vpa_outras.valor
    _ = vpd_uso_bens.valor
    _ = vpd_transf.valor
    _ = vpd_perdas_ativos.valor
    _ = vpd_outras.valor

    lbl_res_pat.text = (
        f"Resultado Patrimonial do Período (VPA {formatar_brl(vpa_t)} - "
        f"VPD {formatar_brl(vpd_t)}): {formatar_brl(resultado)}"
    )
    lbl_vpa_composicao.text = (
        f"Transferências Recebidas ({formatar_brl(t_rec)}) sobre VPA Total: "
        f"{formatar_pct(t_rec, vpa_t)} | Reavaliação de Ativos: "
        f"{formatar_brl(reav)}"
    )
    lbl_vpd_composicao.text = (
        f"Pessoal e Encargos ({formatar_brl(pess)}) + Benefícios "
        f"({formatar_brl(prev)}): {formatar_brl(pess + prev)} sobre VPD "
        f"Total ({formatar_pct(pess + prev, vpd_t)}) | Constituição de "
        f"Provisões: {formatar_brl(prov)} | Depreciação: {formatar_brl(dep)}"
    )

    alertas = []
    if resultado < 0:
      alertas.append(
          f"Déficit patrimonial no período de {formatar_brl(abs(resultado))}."
      )
    if vpa_t > 0 and (t_rec / vpa_t) > 0.40:
      alertas.append(
          f"Alta dependência de transferências recebidas "
          f"({formatar_brl(t_rec)}, {formatar_pct(t_rec, vpa_t)} da VPA)."
      )
    if vpd_t > 0 and (prov / vpd_t) > 0.30:
      alertas.append(
          f"Constituição de provisões ({formatar_brl(prov)}) representa "
          f"{formatar_pct(prov, vpd_t)} da VPD — revisar premissas "
          "atuariais/judiciais."
      )

    if alertas:
      lbl_alerta_vp.text = (
          "Alertas de Variações Patrimoniais: " + " | ".join(alertas)
      )
      lbl_alerta_vp.classes(
          replace="font-bold mt-2 p-2 rounded bg-red-1 text-red-700"
      )
    else:
      lbl_alerta_vp.text = (
          "Controle Interno: resultado patrimonial superavitário e sem "
          "alertas críticos."
      )
      lbl_alerta_vp.classes(replace="font-bold mt-2 text-positive")

  for campo in (
      vpa_trib,
      vpa_contrib,
      vpa_transf,
      vpa_ganhos_ativos,
      vpa_reavaliacao,
      vpa_fin,
      vpa_outras,
      vpa_total,
      vpd_pessoal,
      vpd_benef,
      vpd_uso_bens,
      vpd_depreciacao,
      vpd_transf,
      vpd_perdas_ativos,
      vpd_outras,
      vpd_provisoes,
      vpd_total,
  ):
    campo.on_change(recalcular_vp)

  recalcular_vp()


@ui.page("/")
def pagina_balancos():
  ui.label(
      "Controle Interno — Balanços Contábeis (Francisco Morato)"
  ).classes("text-h5 font-bold")

  with ui.tabs().classes("w-full") as abas:
    aba_orc = ui.tab("Balanço Orçamentário")
    aba_pat = ui.tab("Balanço Patrimonial")
    aba_fin = ui.tab("Balanço Financeiro")
    aba_vp = ui.tab("Variações Patrimoniais")

  with ui.tab_panels(abas, value=aba_orc).classes("w-full"):
    with ui.tab_panel(aba_orc):
      montar_aba_orcamentario()

    with ui.tab_panel(aba_pat):
      montar_aba_patrimonial()

    with ui.tab_panel(aba_fin):
      montar_aba_financeiro()

    with ui.tab_panel(aba_vp):
      montar_aba_variacoes_patrimoniais()


ui.run(
    host="0.0.0.0",
    port=int(os.environ.get("PORT", 8080)),
    reload=False,
    show=False,
)
