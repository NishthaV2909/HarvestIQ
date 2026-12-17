HarvestIQ

Client Questions and Clarifications

Project: HarvestIQ - Phase 1: Data Foundation and Market Analytics
Client: Tapi Valley Banana Growers Co-operative Society Ltd.
Client Representative: Prashant Mahajan, Secretary
Project Team: Team 14
Document Status: Client Clarifications Recorded
Last Updated: 17 December 2026

1. Business Requirements and Transaction Rules

Q1. How should transaction rates be interpreted when the unit is not explicitly mentioned?

Client Clarification:

Rates should follow the interpretation specified in the BRD, with rates treated as per kilogram unless otherwise stated.

BRD Rate Interpretation:

Below INR 50: Per kilogram.

INR 50 to INR 600: Per 13 kg carton.

Above INR 600: Per quintal.

All rates will be standardised to INR/kg for analytical comparisons.

Q2. How should the packhouse cost be applied?

Client Clarification:

The packhouse cost is INR 3 per kg and applies to all produce processed.

Q3. How should rejected export fruit be valued?

BRD Requirement:

Rejected export fruit is sold locally at the Local B price of the day.

Pending Clarification:

The treatment of dates with missing Local B prices requires a documented and approved fallback method.

Q4. Which APMC market should be used as the reference market?

Client Clarification:

Raver APMC is the primary reference market.

Jalgaon APMC should be used only when Raver data is unavailable on the same date.

Q5. Which market-price benchmark should be used for export comparisons?

Client Clarification:

Export sale prices should be compared with the Raver APMC maximum price.

Q6. How should rejection values in REJECT_KG be interpreted?

Client Clarification:

Values less than or equal to 20 represent percentages.

Values greater than 20 represent kilograms.

Q7. How should Jain G-9 variety values be standardised?

Client Clarification:

Jain G-9 should be standardised to G-9.

Q8. Should other operating expenses be included in profitability calculations?

Client Clarification:

Only expenses documented in the supplied client documents should be included.

Shipping costs per container will not be estimated without supporting data.

2. Monthly Transaction Files

Q9. Are the supplied monthly transaction registers complete?

Client Response:

The supplied documents and transaction registers represent the complete available historical dataset.

Q10. What should happen to ambiguous or unreconciled records?

Client Clarification:

Records that cannot be reconciled should be set aside, with their reasons documented and reported.

Q11. How should missing values be handled?

Missing values will be assessed according to the field and transaction context.

They will not automatically be replaced with zero or deleted.

Q12. How should repeated transaction numbers be handled?

Repeated transaction numbers will be investigated using source-file provenance and complete row comparisons.

A repeated transaction number alone will not be considered sufficient evidence of a duplicate.

3. Reporting and Analysis

Q13. Are predefined business KPIs available?

Client Response:

No predefined KPIs were specified.

The project team will propose relevant measures based on the BRD, available records, and approved business rules.

Q14. What reporting format should be followed?

The client supplied a Monthly Board Summary template containing the following fields:

Grade: Banana grade.

Bought Quantity: Quantity purchased, in quintals.

Average Rate: Average purchase rate.

Sold Quantity: Quantity sold, in quintals.

Average Sale: Average selling rate.

Rejected Quantity: Quantity rejected.

The report includes the following categories:

Export

Local A

Local B

The project will reproduce this reporting format using validated data.

Q15. How should transaction records be mapped to the board-summary categories?

The exact mapping of source transaction types to Export, Local A, and Local B must be confirmed before final calculations are implemented.

4. Confirmed Client Decisions

The following decisions are based on clarifications received from the client.

D01 - Rate Interpretation

Rate interpretation follows the BRD thresholds, with rates treated as per kilogram unless otherwise stated.

D02 - Packhouse Cost

Packhouse cost is INR 3/kg for all produce processed.

D03 - Reference Market

Raver APMC is the primary reference market. Jalgaon APMC is used only as a same-day fallback when Raver data is unavailable.

D04 - Rejection Quantity Interpretation

REJECT_KG values less than or equal to 20 represent percentages. Values greater than 20 represent kilograms.

D05 - Variety Standardisation

Jain G-9 is standardised to G-9.

D06 - Export Price Benchmark

Export sale prices are compared with the Raver APMC maximum price.

D07 - Operating Expenses

Only expenses supported by supplied client documents are included.

D08 - Unreconciled Records

Unreconciled records are set aside with documented reasons.

D09 - Historical Data Completeness

Supplied historical transaction records are considered the complete available dataset.

D10 - Business KPIs

No predefined KPIs were supplied by the client.

5. Pending Clarifications and Assumptions

The following items are not yet confirmed by the client and must not be treated as approved business decisions.

5.1 Missing Local B Prices

A fallback method is required for dates on which Local B prices are unavailable for valuing rejected export fruit.

5.2 Transaction Type Mapping

The exact mapping of source transaction types to Export, Local A, and Local B requires confirmation.

5.3 Unmapped Records

The treatment of source records that do not directly map to the board-summary categories needs to be established.

5.4 Packhouse Cost Eligibility

The records qualifying as processed produce for packhouse-cost calculations must be identified and verified.

Next Step:

These items will be documented and submitted for approval before the relevant calculations are implemented.

6. Data Handling and Traceability

The project will follow the data governance and traceability principles listed below.

6.1 Original Data Preservation

Original transaction files will remain unchanged throughout the project.

6.2 Complete Row Accounting

Every source row will be accounted for under one of the following categories:

Loaded without changes.

Loaded with a documented correction.

Set aside with a clearly recorded reason.

6.3 Personal Data Protection

Personal names and mobile numbers will not appear in analytical outputs, dashboards, reports, screenshots, or public repositories.

6.4 Farmer Identification

Farmer-level analysis will use party codes instead of personal names.

6.5 Documented Corrections

Data corrections will be implemented through documented code rules. Original source records will not be manually modified.

6.6 Market Data Transparency

Public market-data gaps will be reported rather than silently filled.

6.7 Repository Security

Confidential client documents and raw transaction data will not be uploaded to the public GitHub repository.

7. Conclusion

The client clarifications recorded in this document will serve as a reference for the HarvestIQ Phase 1 implementation.

All confirmed business rules will be incorporated into the technical design. Pending assumptions and unresolved requirements will be documented separately and submitted for approval before implementation.

The project will prioritise data accuracy, transparency, traceability, and consistency with the client's business requirements.

Document End

HarvestIQ - Phase 1: Data Foundation and Market Analytics
Prepared by Team 14
