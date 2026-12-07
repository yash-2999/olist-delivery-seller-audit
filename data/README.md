# Data acquisition
Official source: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
License: CC BY-NC-SA 4.0 (https://creativecommons.org/licenses/by-nc-sa/4.0/). Download and unzip the dataset yourself. Put these exact files in `data/raw/`:

- olist_orders_dataset.csv
- olist_order_items_dataset.csv
- olist_order_reviews_dataset.csv
- olist_order_payments_dataset.csv
- olist_customers_dataset.csv
- olist_sellers_dataset.csv
- olist_products_dataset.csv
- product_category_name_translation.csv

Do not upload original or derived row-level data to GitHub. Geolocation is not needed. `data/demo/` contains only generated synthetic fixture records with DEMO IDs. `src/demo.py` regenerates them with a fixed seed. `outputs/real/` is ignored by Git to avoid accidental redistribution. Attribution and share-alike obligations still apply to any distributed real-data adaptations.
