import pymysql

# 1. Patch the version info tuple 
pymysql.version_info = (2, 2, 7, "final", 0)

# 2. Patch the version string (Django S+ checks this as well)
pymysql.version_="2.2.7"

# 3.Install as the MySQLdb driver
pymysql.install_as_MySQLdb()

print("Successfully patched MySQL driver for Django (Ver 2.2.7)")