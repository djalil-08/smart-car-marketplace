# Smart Car Marketplace

## Web interface

The Flask app provides an overview dashboard and searchable vehicle inventory.
It reads from the PostgreSQL `smart_car` database.

In PowerShell, from the project directory:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:SMART_CAR_DATABASE_URL = "postgresql+psycopg2://postgres@localhost:5432/smart_car"
.\.venv\Scripts\python.exe app.py
```

Set `PGPASSWORD` in the terminal environment to your local PostgreSQL password.
Do not put database credentials in source files or commit them. Open
`http://127.0.0.1:5000` in a browser to use the app.

## Build a Windows executable

The EXE starts the local web server, asks for the PostgreSQL password in its
console window, checks the database connection, and opens the app in a browser.
PostgreSQL must still be installed and running, with the `smart_car` database
already initialized. The EXE does not contain database credentials or database
data.

From PowerShell in the project directory:

```powershell
.\build_exe.ps1
```

The executable is created at `dist\SmartCarMarketplace.exe`. Run it while
PostgreSQL is running, enter the database password when prompted, and keep its
console window open until you are finished. Press Ctrl+C in that window to stop.

## db4o demo

From the `ooodb` directory:

```powershell
javac -cp "lib\db4o-7.2.44.10827-java1.2.jar" -d out src\Db4oDemo.java src\model\*.java
java -cp "out;lib\db4o-7.2.44.10827-java1.2.jar" Db4oDemo
```
