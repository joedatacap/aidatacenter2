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
