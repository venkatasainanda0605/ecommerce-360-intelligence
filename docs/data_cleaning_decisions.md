# E-Commerce 360° — Data Cleaning Decisions

## Source
Olist Brazilian E-Commerce Public Dataset.

## Cleaning Rules

- Preserve original source files without modification.
- Retain all orders, order items, customers, payments, reviews, products, and sellers.
- Validate primary keys, composite keys, and core foreign-key relationships.
- Preserve repeated customer identities for repeat-purchase analysis.
- Retain repeated review identifiers and assign internal review-row identifiers.
- Preserve missing review comments and titles.
- Convert dates and monetary fields to appropriate data types.
- Exclude invalid or incomplete delivery timestamps from the relevant delivery KPI calculations rather than deleting orders.
- Compare actual and estimated delivery calendar dates for on-time delivery classification.
- Label missing product categories as Unknown Category.
- Preserve untranslated category names in their original language.
- Preserve ZIP prefixes as text.
- Defer geolocation transformation until geographic modeling.

## Analytical Model

Maintain separate order-level and item-level fact tables. Summarize payments and reviews to the order level before enriching the order fact table.

Use shared date and customer dimensions and separate product and seller dimensions. Avoid unrestricted joins between tables with different grains.

## Business Metric Limitations

The dataset provides historical marketplace transactions. Merchandise value, freight charges, and payment values are distinct metrics and do not establish company profit or net revenue.

All metric populations and filtering behavior must be documented and validated before dashboard publication.