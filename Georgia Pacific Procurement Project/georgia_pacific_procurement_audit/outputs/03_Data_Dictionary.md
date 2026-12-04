# Data Dictionary

| Field | Meaning |
| --- | --- |
| Invoice ID | Unique supplier invoice identifier |
| Supplier Name | Vendor issuing the invoice |
| Origin Location | Supplier or logistics origin proxy |
| Plant Location | GP destination location proxy |
| Destination Site Type | Facility type receiving the material or service |
| Item Code | Contracted commodity or freight service code |
| Item Description | Business-readable commodity description |
| Pricing Type | Contract formula type: index-pegged, diesel FSC, moisture-adjusted, or fixed-rate |
| Quantity | Payable invoice quantity used in audit math |
| Billed Rate | Unit rate billed by the supplier |
| Contract Rate | Expected unit rate calculated from the contract |
| Environmental Surcharge | Per-unit environmental or handling surcharge billed by supplier |
| Surcharge Cap | Maximum allowable surcharge under contract terms |
| Expected Base Cost | Quantity multiplied by expected contract rate |
| Allowed Surcharge Cost | Maximum allowable surcharge cost |
| Expected Cost | Expected base cost plus allowed surcharge cost |
| Actual Cost | Supplier-billed cost evaluated by the engine |
| Variance Amount | Recoverable leakage amount |
| Variance Percent | Variance divided by expected cost |
| Contract Clause Breached | Contract rule connected to the finding |
| Explanation | Plain-English reason the invoice was flagged |
| Recommended Action | Procurement action suggested by the engine |
