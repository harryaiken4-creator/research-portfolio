"""AI residual demand and CoreWeave renewal sensitivity, 19 December 2026.
All market shares and scenario inputs are hypothetical. USD millions for company data.
Source: https://www.sec.gov/Archives/edgar/data/1769628/000176962826000461/coreweave3q26earningspress.htm
Cash flow and principal schedule: https://www.sec.gov/Archives/edgar/data/1769628/000176962826000465/crwv-20260930.htm
Standard library only. Run: python ai_residual_demand_model.py
"""
def external(demand, internal, structural_share=0):
    return max(demand * structural_share, demand - internal)

def change_pct(value, baseline=30):
    return 100 * (value / baseline - 1)

def renewal(revenue, operating_income, exposure, price_cut, volume_cut):
    lost = revenue * exposure * (1 - (1-price_cut)*(1-volume_cut))
    return lost, operating_income-lost

if __name__ == "__main__":
    print("Internal growth %, no structural floor %, 10% floor %")
    for growth in range(0, 301, 5):
        internal = 70*(1+growth/100)
        print(f"{growth}, {change_pct(external(220, internal)):.2f}, {change_pct(external(220, internal, .1)):.2f}")
    print("\nRenewal scenarios: revenue loss and operating income, USD m")
    for name, e, p, v in [("Mild", .2, .1, .05), ("Moderate", .25, .2, .15), ("Severe", .4, .3, .3)]:
        lost, op = renewal(3661,207,e,p,v)
        print(f"{name}: {lost:.2f}, {op:.2f}")
    print("Selected cash-flow bridge, USD bn:", 5.638-23.558-7.563)
