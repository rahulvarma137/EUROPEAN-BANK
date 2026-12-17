# European Bank — Master Bank Profile Framework

**Reporting period:** 2025  
**Dataset scope:** 10,000 customer records; 14 original fields; derived master dataset with 19 fields.  
**Purpose:** Build an evidence-based bank-profile dashboard from the currently available customer-level dataset.

> **Important scope note:** The project dataset contains customer-level observations. It is not a complete institutional bank dataset. Customer balances are not bank assets, customer estimated salaries are not bank revenue, and customer financial segments are not the bank's investment portfolio. Missing institutional information must remain unavailable rather than being estimated.

## The 7 Intelligence Sections

### 1. Bank Overview Intelligence
**Available / derivable**
- Project name: European Bank
- Reporting year: 2025
- Customer base: 10,000
- Countries represented: France, Germany, Spain
- Customer demographics: age and gender
- Active and inactive customer counts
- Retention and exited-customer counts
- Average products held per customer
- Customer balance overview

**Not available:** verified legal bank name, headquarters, founding year, ownership, regulatory licence, branches, employees, institutional market share.

### 2. Financial Intelligence
**Available / derivable**
- Total customer balance: 764,858,892.88
- Average customer balance: 76,485.89
- Median customer balance: 97,198.54
- Minimum and maximum customer balance
- Zero-balance and positive-balance customer counts
- Estimated customer salary total: 1,000,902,398.81
- Average estimated customer salary: 100,090.24
- Customer credit-score distribution
- Customer financial-value segments

**Not available:** bank balance sheet, assets, liabilities, deposits by account type, equity, capital adequacy, liquidity, NIM, ROA, ROE, audited financial statements.

### 3. Risk Intelligence
**Available / derivable**
- Customer churn rate: 20.37%
- Customer retention rate: 79.63%
- Exited customers: 2,037
- Inactive customers: 4,849
- Active-customer churn: 14.27%
- Inactive-customer churn: 26.85%
- High-balance inactive customers: 1,247
- High-balance disengagement rate: 49.88%
- Credit-score bands and zero-balance indicators
- Country-level customer churn indicators

**Not available:** institutional credit book, NPA, default/loss rates, fraud, cyber risk, operational loss, regulatory capital risk.

### 4. Business Intelligence
**Available / derivable**
- Customer distribution by country
- Customer demographics
- Active/inactive distribution
- Product-count distribution
- Credit-card ownership and penetration
- Customer tenure
- Country-wise balance and churn comparisons
- Customer portfolio composition

**Not available:** branch productivity, transaction volumes, sales pipeline, market share, competitor benchmarking, channel performance, operating costs.

### 5. Investment Intelligence
**Available only as customer-level supporting indicators**
- Customer balance distribution
- Country-wise customer balances
- Estimated customer salary indicators
- Customer financial-value segments
- Customer risk and engagement indicators

**Not available:** bank investment holdings, securities portfolio, asset allocation, investment income, realised/unrealised returns, portfolio duration, investment capital.

### 6. Banking Services Intelligence
**Available / derivable**
- Number of products held per customer
- Product-count distribution
- Credit-card ownership: 7,055 customers
- Credit-card penetration: 70.55%
- Customers without a credit card: 2,945
- Average products per customer: 1.53
- Customer balance and credit-score profile

**Not available:** actual product names, account types, card usage, transactions, loans, mortgages, deposits by product, mobile/internet banking usage, insurance, support and complaint records.

> HasCrCard indicates card ownership, not card usage. NumOfProducts is a count and does not identify the actual products.

### 7. Revenue Intelligence
**Available only as customer-level supporting indicators**
- Customer balance totals and distribution
- Estimated customer salary totals and distribution
- Country-wise customer financial indicators
- Customer portfolio composition

**Not available:** bank revenue, interest income, fee and commission income, net interest income, operating income, profit, cost-to-income ratio, revenue growth, valuation.

> Customer balances and estimated salaries must never be labelled as bank revenue, sales, profit or investment capital.

## Dataset facts
- Reporting year: 2025
- Customer records: 10,000
- Original columns: 14
- Master dataset columns: 19
- Countries: France, Germany, Spain
- Original fields: Year, CustomerId, Surname, CreditScore, Geography, Gender, Age, Tenure, Balance, NumOfProducts, HasCrCard, IsActiveMember, EstimatedSalary, Exited.

## Core customer indicators
| Indicator | Value |
|---|---:|
| Customer churn | 20.37% |
| Customer retention | 79.63% |
| Exited customers | 2,037 |
| Inactive customers | 4,849 |
| Average customer balance | 76,485.89 |
| Average estimated salary | 100,090.24 |
| Average credit score | 650.53 |
| Average products per customer | 1.53 |
| Credit-card ownership | 70.55% |

## Data classification rules
1. **Available:** directly present in the source dataset.
2. **Calculated:** derived transparently from available fields.
3. **Not Available:** not present and not safely inferable from this dataset.
4. Preserve source values and document formulas for derived metrics.
5. Treat churn, inactivity and credit-score bands as analytical indicators, not confirmed customer complaints or proven causes.
6. This dataset is a customer-level analytical sample and does not verify the identity or institutional financial position of a real-world bank.

## Dashboard structure
The Bank Profile dashboard will contain exactly these seven primary sections, in this order:
1. Bank Overview Intelligence
2. Financial Intelligence
3. Risk Intelligence
4. Business Intelligence
5. Investment Intelligence
6. Banking Services Intelligence
7. Revenue Intelligence

Customer Intelligence and Customer Issue Intelligence remain separate customer-level analysis modules, not additional primary Bank Profile sections.
