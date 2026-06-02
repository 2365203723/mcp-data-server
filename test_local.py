from server import list_files, read_file, search_in_files, query_sqlite, describe_table

print("--- list_files ---")
print(list_files("."))

print("\n--- describe_table ---")
print(describe_table("demo.db", "access_log"))

print("\n--- query_sqlite ---")
print(
    query_sqlite(
        "demo.db",
        "SELECT path, COUNT(*) c FROM access_log WHERE status=404 GROUP BY path ORDER BY c DESC",
    )
)
