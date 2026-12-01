from neocloud.equity import DATA, read


def test_seller_principal_and_cash_hurdle_use_one_obligation():
    financing = read(DATA / "equity/agpu.json")["financing"]
    seller = financing["georgia_seller_payoff"]
    for case in seller["illustrations"]:
        paid = case["installments_paid"] * seller["monthly_installment_m"]
        assert abs(paid + case["remaining_payoff_m"] - seller["face_m"]) < 1e-8

    hurdle = seller["net_cash_hurdle"]
    for case in hurdle["scenarios"]:
        total = case["required_monthly_net_cash_m"] * case["cash_generating_months"]
        assert abs(total - seller["face_m"]) < 0.00001

    assert hurdle["realized_site_cash_margin_pct"] is None
    assert hurdle["verified_site_collections_m"] is None
    assert financing["seller_refinancing_review"]["replacement_loan_rate_pct"] is None


def test_record_date_floor_and_awards_have_distinct_populations():
    agpu = read(DATA / "equity/agpu.json")
    bridge = agpu["ownership_audit"]["record_date_bridge"]
    awards = bridge["award_reconciliation"]
    assert bridge["as_of"] == awards["as_of"] == "2026-11-06"
    identified = sum(holder["prefunded_in_beneficial_ownership"] + holder["prefunded_excluded_by_blocker"]
                     for holder in bridge["identified_holders"])
    assert identified == bridge["identified_prefunded"]
    assert bridge["legal_common"] + identified == bridge["partial_economic_shares_floor"] == 20_344_393
    assert awards["total_outstanding_awards"] == awards["vested_included"] + awards["unvested_included"] == 1_422_883
    assert bridge["fully_diluted_shares"] is None

    residual = agpu["valuation"]["common_residual_sensitivity"]
    for case in residual["scenarios"]:
        assert round(residual["hypothetical_residual_m"] * 1e6 / case["shares"], 3) == case["residual_per_share_usd"]


def test_cost_and_payoff_scenarios_keep_missing_collections_and_terms_unknown():
    agpu = read(DATA / "equity/agpu.json")
    analysis = agpu["financing"]
    seller = analysis["georgia_seller_payoff"]
    hurdle = seller["net_cash_hurdle"]
    for case in hurdle["scenarios"]:
        pct = case["required_monthly_net_cash_m"] / (hurdle["lifetime_revenue_m"] / hurdle["term_months"]) * 100
        assert case["required_pre_seller_cash_margin_pct"] == round(pct, 1)
    loan = analysis["seller_refinancing_review"]
    assert loan["scenario_status"] == hurdle["scenario_status"] == "illustration"
    assert loan["seller_payoff_m"] == seller["illustrations"][-1]["remaining_payoff_m"]
    fee = loan["gross_new_principal_m"] * loan["withheld_fee_pct"] / 100
    assert round(fee, 6) == loan["fee_m"]
    assert round(loan["gross_new_principal_m"] - fee, 6) == loan["net_proceeds_to_seller_m"] == loan["seller_payoff_m"]
    assert loan["excess_proceeds_to_common_m"] == 0
    for case in loan["interest_only_scenarios"]:
        assert round(loan["gross_new_principal_m"] * case["rate_pct"] / 100, 6) == case["annual_cash_interest_m"]
    assert loan["replacement_loan_rate_pct"] is None and loan["actual_replacement_draw_m"] is None
    for key in ("verified_site_collections_m", "net_site_operating_cash_m", "cash_available_to_common_m", "per_share_residual_usd"):
        assert analysis["cash_to_common"][key] is None
    assert analysis["site_cost_review"]["net_power_cost_m"] is None
    assert agpu["report"]["target_12m"] is None


def test_published_georgia_report_preserves_the_two_sides_and_decision(tmp_path):
    from scripts.build_neocloud_watch import build
    from html import unescape

    build(output=tmp_path, release=True)
    company = read(tmp_path / "api/v1/companies/AGPU.json")["data"]
    report = unescape((tmp_path / "research/agpu/index.html").read_text())
    assert len(company["report"]["decision_triggers"]) == 2
    for trigger in company["report"]["decision_triggers"]:
        assert trigger in report
    for key in ("duos_q3", "duos_outlook", "georgia", "purchase_agreement", "proxy"):
        assert company["sources"][key]["url"] in report
    for fact in ("$6.5M", "117.7%", "$35.02M", "$4.20M", "$6.30M", "1,422,883", "Conflict disclosure"):
        assert fact in report
    assert company["financing"]["analysis"]["cash_to_common"]["cash_available_to_common_m"] is None
    assert company["report"]["target_12m"] is None
