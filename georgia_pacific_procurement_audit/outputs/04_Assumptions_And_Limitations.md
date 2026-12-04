# Assumptions And Limitations

## Assumptions

- The project uses mock invoices and a mock Master Service Agreement.
- Commodity categories are selected to resemble high-volume GP procurement categories.
- The 75-site location file is a public operating-network proxy provided for portfolio demonstration.
- Index values are simulated baselines inspired by industrial benchmark structures such as pulp/paper, recovered fiber, and chemical indices.
- The diesel fuel surcharge matrix is modeled after DOE-style weekly on-highway diesel price banding.
- The leakage threshold is set at $25,000 for demonstration of escalation logic.

## Limitations

- The project does not use GP internal ERP, procurement, AP, contract, or supplier master data.
- It does not access paid commodity indices such as Fastmarkets RISI or Argus.
- It does not represent Georgia-Pacific's actual supplier contracts, actual prices, actual invoice volume, or actual operational exposure.
- The LLM layer is optional and is used only for drafting communication, not for calculating financial variance.

## Real Deployment Path

In a production deployment, the mock CSV files would be replaced by ERP/AP invoice tables, contract lifecycle management data, supplier master data, approved index feeds, and a controlled workflow for credit memo recovery.

## Consulting Interpretation

The findings should be interpreted as a proof of capability rather than a statement about Georgia-Pacific's actual suppliers or internal controls. The case demonstrates how a procurement control tower could combine deterministic analytics and generative documentation to reduce contract leakage.
