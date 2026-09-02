# SQL Query Outputs

## 01_chargeback_impact

```text
 chargeback_transactions  unique_users_affected  total_chargeback_amount_inr
                      28                     27                        54472
```

## 02_top_risk_transactions

```text
transaction_id  user_id  amount_inr  risk_score
     TXN200004      355        4999         100
     TXN100156       21        2999         100
     TXN200007      358         999         100
     TXN100436      330         799         100
     TXN100498      154         499         100
     TXN100003       92          49         100
     TXN100389       19          49         100
     TXN100029        3        1499          99
     TXN100289      330        1499          99
     TXN100324      177          99          99
```

## 03_merchant_chargeback_groups

```text
 merchant_id  chargebacks  chargeback_amount_inr
          39            3                  10997
          27            3                   4047
          29            3                   3897
          40            2                   5148
          10            2                   5048
```

## 04_burner_accounts

```text
transaction_id  user_id         signup_date    transaction_time  amount_inr  risk_score
     TXN200000      351 2026-01-15 06:00:00 2026-01-30 06:00:00        1999          79
     TXN200001      352 2025-12-31 12:00:00 2026-01-11 12:00:00        4999          95
     TXN200002      353 2026-01-10 14:00:00 2026-01-21 14:00:00        1999          79
     TXN200003      354 2025-12-29 19:00:00 2026-01-21 19:00:00        4999          80
     TXN200004      355 2026-01-05 12:00:00 2026-01-16 12:00:00        4999         100
     TXN200005      356 2026-01-18 07:00:00 2026-01-29 07:00:00        2999          96
     TXN200006      357 2026-01-19 11:00:00 2026-01-23 11:00:00        1999          88
     TXN200007      358 2026-01-06 05:00:00 2026-01-28 05:00:00         999         100
     TXN200008      359 2026-01-18 22:00:00 2026-01-25 22:00:00        2999          96
     TXN200009      360 2025-12-22 13:00:00 2026-01-13 13:00:00        1999          90
     TXN200010      361 2026-01-11 07:00:00 2026-01-20 07:00:00        4999          95
     TXN200011      362 2026-01-08 02:00:00 2026-01-23 02:00:00        4999          88
     TXN200012      363 2026-01-06 17:00:00 2026-01-23 17:00:00         999          95
     TXN200013      364 2026-01-04 22:00:00 2026-01-22 22:00:00         999          73
     TXN200014      365 2025-12-27 21:00:00 2026-01-18 21:00:00        1999          90
```

## 05_velocity_attacks

```text
 user_id   ten_minute_bucket       cluster_start  txn_count
     200 2026-01-01 22:00:00 2026-01-01 22:00:00          4
     314 2026-01-02 18:00:00 2026-01-02 18:00:00          4
     154 2026-01-02 22:00:00 2026-01-02 22:00:00          4
      59 2026-01-09 21:00:00 2026-01-09 21:00:00          4
      73 2026-01-12 09:00:00 2026-01-12 09:00:00          4
     229 2026-01-12 12:00:00 2026-01-12 12:00:00          4
     287 2026-01-14 14:00:00 2026-01-14 14:00:00          4
     345 2026-01-23 09:00:00 2026-01-23 09:00:00          4
```

## 06_merchants_with_no_chargebacks

```text
 merchant_id merchant_name region  txn_count  chargebacks
          16  Merchant_016   West         20            0
           9  Merchant_009  North         18            0
          30  Merchant_030   West         17            0
          22  Merchant_022  South         16            0
          34  Merchant_034  South         16            0
          21  Merchant_021   East         14            0
          35  Merchant_035   East         14            0
          12  Merchant_012   East         13            0
          17  Merchant_017  North         13            0
          14  Merchant_014   East         12            0
```

## 07_unique_days_vs_transactions

```text
 merchant_id  transaction_count  unique_days_transacted
          16                 20                      15
          37                 19                      16
          29                 19                      13
           9                 18                      14
          30                 17                      13
```

