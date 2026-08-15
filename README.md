# 📚 Personal Book Library Manager

A Streamlit web application for managing and analyzing a personal book collection using **Python**, **Streamlit**, **Pandas**, **pyodbc**, and **Microsoft SQL Server**.

The application provides a simple interface for browsing your collection, adding new books, and viewing statistics about your reading library.

## ✨ Features

### 📚 Browse Library

View your book collection in an interactive table with information including:

* Book title
* Author
* Series and series order
* Physical/digital location
* Reading status
* Personal rating

The library can be searched by:

* Title
* Author
* Location

Books can also be filtered by reading status:

* `To Read`
* `Reading`
* `Read`
* `DNF`

### ➕ Add New Books

The **Add New Book** form allows you to record:

* Title
* Author
* Publisher
* Genre
* Format
* ISBN
* Publication year
* Storage location
* Reading status
* Series information
* Personal rating
* Personal review/notes

Books are submitted to the SQL Server database through the `sp_AddBook` stored procedure.

### 📊 Library Dashboard

The dashboard provides collection-level statistics, including:

* Total number of books
* Number of unique authors
* Average personal rating
* Reading completion percentage
* Reading-status breakdown
* Books by genre
* Books by format
* Books by physical/digital location

Charts and tables are generated directly from the SQL Server data.

## 🛠️ Technology Stack

| Technology                                      | Purpose                             |
| ----------------------------------------------- | ----------------------------------- |
| [Python](https://www.python.org/)               | Application language                |
| [Streamlit](https://streamlit.io/)              | Web application framework           |
| [Pandas](https://pandas.pydata.org/)            | Data processing and tabular display |
| [pyodbc](https://github.com/mkleehammer/pyodbc) | SQL Server connectivity             |
| Microsoft SQL Server                            | Database                            |
| ODBC Driver 17 for SQL Server                   | Database driver                     |

The application is configured for **Python 3.11** in its development container.

## 📁 Project Structure

```text
NewRepo/
├── .devcontainer/
│   └── devcontainer.json
├── .github/
│   └── workflows/
│       ├── python-package-conda.yml
│       └── python-publish.yml
├── .gitattributes
├── .gitignore
└── app.py
```

### `app.py`

The main Streamlit application. It contains the UI, database connection logic, SQL queries, book-entry form, library browser, and dashboard.

### `.devcontainer/`

Contains the development-container configuration. The repository is configured around a Python 3.11 development environment and automatically starts the Streamlit application on port `8501`.

### `.github/workflows/`

Contains GitHub Actions workflows for Python/Conda linting and testing, as well as a template workflow for building and publishing a Python package.

## 🚀 Getting Started

### Prerequisites

Before running the application, you will need:

* Python 3.11 or compatible Python installation
* Microsoft SQL Server
* ODBC Driver 17 for SQL Server
* A SQL Server database named `PersonalLibrary`
* The database schema and stored procedures expected by the application
* Python packages:

  * `streamlit`
  * `pandas`
  * `pyodbc`

> **Database setup is required.** The current repository contains the application code but does not include the SQL schema or database initialization scripts.

### 1. Clone the Repository

```bash
git clone https://github.com/Planohub/NewRepo.git
cd NewRepo
```

### 2. Install Python Dependencies

Create and activate a virtual environment:

```bash
python -m venv .venv
```

#### Windows

```powershell
.venv\Scripts\activate
```

#### macOS/Linux

```bash
source .venv/bin/activate
```

Install the required packages:

```bash
pip install streamlit pandas pyodbc
```

### 3. Configure SQL Server

The application currently connects using:

```text
DRIVER={ODBC Driver 17 for SQL Server};
SERVER=localhost\SQLEXPRESS;
DATABASE=PersonalLibrary;
Trusted_Connection=yes;
```

This means the default configuration expects a local SQL Server Express instance named `SQLEXPRESS` with Windows/Trusted Authentication.

Create the required `PersonalLibrary` database and ensure the schema contains the tables and database objects used by the application.

The application currently expects objects including:

* `Books`
* `BookAuthors`
* `Genres`
* `BookGenres`
* `Formats`
* `Locations`
* `vw_BookDetails`
* `sp_AddBook`

If your SQL Server installation uses a different server or instance name, update the connection string in `app.py`.

### 4. Start the Application

Run:

```bash
streamlit run app.py
```

Streamlit will provide a local URL, typically:

```text
http://localhost:8501
```

## 🐳 Development Container / Codespaces

The repository includes a `.devcontainer/devcontainer.json` configuration based on Microsoft's Python 3.11 development-container image.

The container configuration installs project dependencies when available and launches:

```bash
streamlit run app.py --server.enableCORS false --server.enableXsrfProtection false
```

Port `8501` is configured for automatic forwarding and previewing.

> **Note:** A development container does not provide the SQL Server database required by the application. You will still need access to a compatible SQL Server instance.

## 🗄️ Database Architecture

The application uses SQL Server as its persistent data layer.

The library browser reads from the `vw_BookDetails` SQL view rather than assembling the complete book information from individual tables in Python.

Adding a book calls the stored procedure:

```sql
EXEC sp_AddBook
```

with parameters for the book's metadata, author, genre, format, location, reading status, rating, and notes.

The dashboard queries the underlying relational tables to calculate collection statistics.

## 🔍 Application Workflow

```text
                    ┌─────────────────────┐
                    │   Streamlit App     │
                    │       app.py        │
                    └──────────┬──────────┘
                               │
                 ┌─────────────┼─────────────┐
                 │             │             │
                 ▼             ▼             ▼
          Browse Library   Add New Book   Dashboard
                 │             │             │
                 │             ▼             │
                 │       sp_AddBook          │
                 │             │             │
                 └─────────────┼─────────────┘
                               ▼
                    ┌─────────────────────┐
                    │   SQL Server        │
                    │   PersonalLibrary   │
                    └─────────────────────┘
```

## 🧪 Testing and CI

The repository includes a GitHub Actions workflow intended to:

1. Set up Python 3.10
2. Configure Conda
3. Install dependencies from `environment.yml`
4. Run `flake8`
5. Run `pytest`

The workflow currently references `environment.yml` and tests with `pytest`; those files/tests are not present in the visible repository structure, so the CI configuration may require additional project setup before it can run successfully.

## ⚙️ Configuration

The SQL Server connection is currently hard-coded in `app.py`.

For production or shared deployments, consider moving database configuration into environment variables or Streamlit secrets rather than storing connection details directly in source code.

For example:

```python
import os

server = os.environ["DB_SERVER"]
database = os.environ["DB_NAME"]
```

This makes it easier to use different databases for development, testing, and production.

## 🔐 Security Considerations

Before deploying the application publicly:

* Do not expose database credentials in source code.
* Use environment variables or a secrets manager for database configuration.
* Restrict SQL Server access to trusted hosts.
* Use least-privilege database credentials.
* Consider encrypted database connections.
* Review Streamlit security settings before deploying outside a trusted network.

The current application uses Windows Trusted Authentication, which is appropriate for some local development environments but may need to be changed for remote or hosted deployments.

## 🧭 Future Improvements

Potential improvements include:

* [ ] Add database schema and seed scripts to the repository
* [ ] Add `requirements.txt` or `pyproject.toml`
* [ ] Move database configuration to environment variables/Streamlit secrets
* [ ] Add automated tests
* [ ] Add database connection validation on startup
* [ ] Add book editing and deletion
* [ ] Add sorting and more advanced filtering
* [ ] Add pagination for large libraries
* [ ] Add book-cover images
* [ ] Add CSV/Excel import and export
* [ ] Add ISBN lookup
* [ ] Add reading-progress tracking
* [ ] Add yearly reading statistics
* [ ] Add authentication for multi-user deployments

## 🤝 Contributing

Contributions are welcome.

1. Fork the repository.
2. Create a feature branch:

```bash
git checkout -b feature/my-feature
```

3. Make your changes.
4. Test the application locally.
5. Commit your changes:

```bash
git commit -m "Add my feature"
```

6. Push your branch:

```bash
git push origin feature/my-feature
```

7. Open a pull request.

## 📄 License

No license is currently specified in the repository.

If this project is intended to be distributed or used as open source, add an appropriate license file such as `LICENSE`.

## 📌 Project Status

This project is an early-stage personal library management application. The current repository contains the Streamlit frontend/application logic and development configuration, while the SQL Server database layer is expected to be provided separately.

---

**Repository:** https://github.com/Planohub/NewRepo
