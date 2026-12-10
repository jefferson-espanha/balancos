import os
from nicegui import ui


def formatar_brl(valor: float) -> str:
  numero = float(valor or 0.0)
  sinal = "-" if numero < 0 else ""
  absoluto = abs(numero)
  parte_inteira, parte_decimal = f"{absoluto:,.2f}".split(".")
  inteira_br = parte_inteira.replace(",", ".")
  return f"{sinal}R$ {inteira_br},{parte_decimal}"


def formatar_indice(numerador: float, denominador: float) -> str:
  if not denominador or denominador == 0:
    return "N/D"
  return f"{(numerador / denominador):.2f}"


def formatar_pct(parte: float, total: float) -> str:
  if not total or total == 0:
    return "0,00%"
  return f"{((parte / total) * 100):.2f}%".replace(".", ",")


def criar_campo_moeda(label: str, valor_inicial: float):
  return ui.number(
      label=label,
      value=float(valor_inicial),
      format="%.2f",
      step=1000.0,
  ).classes("w-full")


def montar_aba_orcamentario():
  ui.label("Balanço Orçamentário (Anexo 12) — Controle Interno").classes(
      "text-h6 font-bold"
  )
  ui.label(
      "Valores de referência consolidados (2025) — editáveis para simulação."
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
    lbl_alerta_orc = ui.label().classes("font-bold mt-2")

  def recalcular_orcamentario(_=None):
    rp = float(rec_prev_atual.value or 0.0)
    rr = float(rec_realizada.value or 0.0)
    da = float(desp_dot_atual.value or 0.0)
    de = float(desp_empenhada.value or 0.0)
    dl = float(desp_liquidada.value or 0.0)
    dp = float(desp_paga.value or 0.0)
    id_val = float(invest_dot_atual.value or 0.0)
    ie_val = float(invest_empenhado.value or 0.0)

    lbl_exec_rec.text = (
        f"Realização da Receita vs. Previsão Atualizada: {formatar_pct(rr, rp)} "
        f"(Saldo: {formatar_brl(rr - rp)})"
    )
    lbl_exec_emp.text = (
        f"Empenho vs. Dotação Atualizada: {formatar_pct(de, da)} "
        f"(Saldo de Dotação: {formatar_brl(da - de)})"
    )
    lbl_exec_liq.text = (
        f"Liquidação vs. Empenhado: {formatar_pct(dl, de)} "
        f"(Empenhado a Liquidar: {formatar_brl(de - dl)})"
    )
    lbl_exec_pag.text = (
        f"Pagamento vs. Liquidado: {formatar_pct(dp, dl)} "
        f"(Liquidado a Pagar: {formatar_brl(dl - dp)})"
    )
    lbl_exec_inv.text = (
        f"Execução de Investimentos (Empenhado / Dotação): "
        f"{formatar_pct(ie_val, id_val)}"
    )

    alertas = []
    if rp > 0 and (rr / rp) < 0.90:
      alertas.append("Realização da receita abaixo de 90% da previsão.")
    if id_val > 0 and (ie_val / id_val) < 0.50:
      alertas.append("Execução de investimentos abaixo de 50% da dotação.")
    if (de - dl) > 0:
      alertas.append(
          f"Há {formatar_brl(de - dl)} empenhados ainda não liquidados."
      )

    if alertas:
      lbl_alerta_orc.text = "Alertas de Controle Interno: " + " | ".join(
          alertas
      )
      lbl_alerta_orc.classes(replace="font-bold mt-2 text-negative")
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
    campo.on_value_change(recalcular_orcamentario)

  recalcular_orcamentario()


def montar_aba_patrimonial():
  ui.label("Balanço Patrimonial (Anexo 14) — Liquidez e Solvência").classes(
      "text-h6 font-bold"
  )
  ui.label(
      "Cálculo de Liquidez Imediata, Liquidez Seca, Liquidez Corrente e "
      "estrutura financeira/patrimonial (2025)."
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
    ui.label("Índices de Liquidez e Diagnóstico Patrimonial").classes(
        "font-bold text-subtitle1"
    )
    lbl_liq_imediata = ui.label().classes("font-bold")
    lbl_liq_seca = ui.label().classes("font-bold")
    lbl_liq_corrente = ui.label().classes("font-bold")
    lbl_cob_fin = ui.label()
    lbl_peso_trab = ui.label()
    lbl_alerta_pat = ui.label().classes("font-bold mt-2")

  def recalcular_patrimonial(_=None):
    cx = float(caixa_equiv.value or 0.0)
    ac = float(ativo_circ.value or 0.0)
    est = float(estoques.value or 0.0)
    pc = float(passivo_circ.value or 0.0)
    af = float(ativo_fin.value or 0.0)
    pf = float(passivo_fin.value or 0.0)
    trab = float(obrig_trab_prev.value or 0.0)
    _ = float(aplic_curto.value or 0.0)
    _ = float(creditos_curto.value or 0.0)
    _ = float(fornec_curto.value or 0.0)
    _ = float(passivo_nao_circ.value or 0.0)
    _ = float(provisoes_lp.value or 0.0)

    liq_imed = formatar_indice(cx, pc)
    liq_seca = formatar_indice(ac - est, pc)
    liq_corr = formatar_indice(ac, pc)

    lbl_liq_imediata.text = (
        f"Liquidez Imediata (Caixa e Equiv. / Passivo Circulante): {liq_imed}"
    )
    lbl_liq_seca.text = (
        f"Liquidez Seca ((Ativo Circulante - Estoques) / Passivo Circulante): "
        f"{liq_seca}"
    )
    lbl_liq_corrente.text = (
        f"Liquidez Corrente (Ativo Circulante / Passivo Circulante): {liq_corr}"
    )
    lbl_cob_fin.text = (
        f"Cobertura Financeira (Ativo Financeiro / Passivo Financeiro): "
        f"{formatar_indice(af, pf)} | Saldo: {formatar_brl(af - pf)}"
    )
    lbl_peso_trab.text = (
        "Participação de Obrigações Trabalhistas/Previdenciárias no Passivo "
        f"Circulante: {formatar_pct(trab, pc)}"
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

    if alertas:
      lbl_alerta_pat.text = "Alertas Patrimoniais: " + " | ".join(alertas)
      lbl_alerta_pat.classes(replace="font-bold mt-2 text-warning")
    else:
      lbl_alerta_pat.text = (
          "Controle Interno: indicadores de liquidez imediata e seca acima de "
          "1,00."
      )
      lbl_alerta_pat.classes(replace="font-bold mt-2 text-positive")

  for campo in (
      caixa_equiv,
      aplic_curto,
      creditos_curto,
      estoques,
      ativo_circ,
      ativo_fin,
      passivo_circ,
      obrig_trab_prev,
      fornec_curto,
      passivo_nao_circ,
      provisoes_lp,
      passivo_fin,
  ):
    campo.on_value_change(recalcular_patrimonial)

  recalcular_patrimonial()


def montar_aba_financeiro():
  ui.label("Balanço Financeiro (Anexo 13) — Disponibilidades e Extraorçamentário").classes(
      "text-h6 font-bold"
  )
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
    lbl_alerta_fin = ui.label().classes("font-bold mt-2")

  def recalcular_financeiro(_=None):
    si = float(saldo_inicial.value or 0.0)
    sf = float(saldo_final.value or 0.0)
    rv = float(rec_vinc.value or 0.0)
    dv = float(desp_vinc.value or 0.0)
    re_val = float(rec_extra.value or 0.0)
    pe_val = float(pag_extra.value or 0.0)
    _ = float(rec_ord.value or 0.0)
    _ = float(deducoes_rec.value or 0.0)
    _ = float(transf_rec.value or 0.0)
    _ = float(desp_ord.value or 0.0)
    _ = float(transf_conc.value or 0.0)

    var_caixa = sf - si
    lbl_var_caixa.text = (
        f"Variação do Saldo em Espécie: {formatar_brl(var_caixa)} "
        f"({formatar_pct(var_caixa, si)} sobre o saldo inicial)"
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
          "Houve redução do saldo em espécie no encerramento do exercício."
      )
    if (rv - dv) < 0:
      alertas.append(
          "Despesas vinculadas superaram receitas vinculadas no período."
      )
    if abs(re_val - pe_val) > 50000000:
      alertas.append(
          "Volume elevado de movimentação extraorçamentária; revisar "
          "conciliação de depósitos/restos a pagar."
      )

    if alertas:
      lbl_alerta_fin.text = "Alertas Financeiros: " + " | ".join(alertas)
      lbl_alerta_fin.classes(replace="font-bold mt-2 text-warning")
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
    campo.on_value_change(recalcular_financeiro)

  recalcular_financeiro()


@ui.page("/")
def pagina_balancos():
  ui.label("Controle Interno — Balanços Contábeis (Francisco Morato)").classes(
      "text-h5 font-bold"
  )

  with ui.tabs().classes("w-full") as abas:
    aba_orc = ui.tab("Balanço Orçamentário")
    aba_pat = ui.tab("Balanço Patrimonial")
    aba_fin = ui.tab("Balanço Financeiro")

  with ui.tab_panels(abas, value=aba_orc).classes("w-full"):
    with ui.tab_panel(aba_orc):
      montar_aba_orcamentario()

    with ui.tab_panel(aba_pat):
      montar_aba_patrimonial()

    with ui.tab_panel(aba_fin):
      montar_aba_financeiro()


ui.run(
    host="0.0.0.0",
    port=int(os.environ.get("PORT", 8080)),
    reload=False,
    show=False,
)
