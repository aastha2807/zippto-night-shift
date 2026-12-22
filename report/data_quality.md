\# Data quality



Raw rows: 340,249

Delivered orders after cleaning: 316,981



| Issue | Rows affected | Fix |

|---|---|---|

| UTC and IST times mixed | 102,224 | Added 5:30 to UTC times |

| Different spellings of city names | 102,359 | Mapped to 4 cities |

| Duplicate orders | 3,702 | Kept one row per order\_id |

| Test orders | 900 | Removed |

| Refunds stored as negative rows | 10,128 | Joined to the original order |

| Cancelled orders | 8,793 | Left out |



City, refund and cancelled counts are from the raw file. Test orders are counted after removing duplicates.

