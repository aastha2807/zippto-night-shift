import sys
import duckdb

query = open(sys.argv[1]).read()
print(duckdb.sql(query).df().to_string(index=False))