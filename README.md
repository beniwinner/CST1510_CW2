 <div align="center">

# Quake Watch – Earthquake Monitoring System

**A web application for monitoring earthquake data, exploring interactive charts and asking AI-assisted questions about earthquake activity.**

[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/built%20with-Streamlit-ff4b4b.svg)](https://streamlit.io/)

[GitHub Repository](https://github.com/beniwinner/CST1510_CW2)

</div>

---

## About

Quake Watch is a web-based earthquake monitoring application developed for CST1510. It retrieves earthquake information from the United States Geological Survey (USGS) API and allows logged-in users to explore earthquake records, view charts and dashboard summaries, manage data, and ask an AI assistant questions about the information.

The application uses Python, Streamlit and an SQLite database to retrieve, process, store and present earthquake information.

**Data source:** [USGS Earthquake API](https://earthquake.usgs.gov/fdsnws/event/1/query)

## Features

- **User authentication** – user registration, login and session management.
- **Earthquake data retrieval** – fetches earthquake information from the USGS API.
- **Data processing** – saves retrieved information to CSV and loads it into the database.
- **Interactive dashboard** – presents earthquake information through summary metrics and charts.
- **Data management** – allows users to search, view, add, edit and delete earthquake records.
- **AI assistant** – allows logged-in users to ask questions about earthquake information.
- **SQLite database** – stores earthquake records and application information.
- **Automated testing** – includes pytest tests to check application functionality.

## Tech Stack

| Area | Tools |
|---|---|
| Programming language | Python |
| Web application | Streamlit |
| Database | SQLite |
| Data processing | pandas |
| External data source | USGS Earthquake API |
| HTTP requests | requests |
| Password security | Password hashing using bcrypt |
| Testing | pytest |
| Version control | Git and GitHub |

## Getting Started

**Prerequisites:** Python 3.11 or later and Git.

### Installation

Clone the repository:

```bash
git clone https://github.com/beniwinner/CST1510_CW2.git
cd CST1510_CW2
```

Create and activate a virtual environment.

**Windows:**

```bash
python -m venv .venv
.venv\Scripts\activate
```

**macOS/Linux:**

```bash
python -m venv .venv
source .venv/bin/activate
```

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

### Prepare the data

Run the following scripts in order:

```bash
python fetch_data.py
python load_data.py
```

- `fetch_data.py` retrieves earthquake information from the USGS API and saves it in `DATA/raw.csv`.
- `load_data.py` loads the retrieved CSV data into the application database.

### Run the application

Start Quake Watch:

```bash
streamlit run main.py
```

The application will open in your web browser.

### Configuration

The Ask AI page requires an API key.

1. Copy `.streamlit/secrets.toml.example`.
2. Rename the copy to `.streamlit/secrets.toml`.
3. Add the required API key using the configuration format provided in the example file.

**Important:** Never upload `.streamlit/secrets.toml` or expose your private API key on GitHub.

## Usage

1. Start the application using Streamlit.
2. Register a new account or log in.
3. Open the **Data** page to explore earthquake records.
4. Navigate to the **Dashboard** page to view earthquake summaries and charts.
5. Use the **Manage** page to search, add, edit or delete records.
6. Open the **Ask AI** page to ask questions about earthquake information.

## Project Structure

```text
CST1510_CW2/
│
├── DATA/
│   └── raw.csv
│
├── app_model/
│   ├── db.py
│   ├── schema.py
│   ├── users.py
│   ├── records.py
│   ├── session.py
│   └── ai.py
│
├── pages/
│   ├── 1_Data.py
│   ├── 2_Dashboard.py
│   ├── 3_Manage.py
│   └── 4_Ask_AI.py
│
├── tests/
│
├── .streamlit/
│   └── secrets.toml.example
│
├── fetch_data.py
├── load_data.py
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Security

- Passwords are protected using password hashing rather than being stored as plain text.
- User authentication and session management are handled through the application modules.
- Database operations are managed through the database and records modules.
- API credentials are configured through Streamlit secrets.
- The actual secrets file should remain private and must not be committed to GitHub.

## Deployment (optional)

Quake Watch can be deployed using [Streamlit Community Cloud](https://share.streamlit.io/).

To deploy:

1. Push the project repository to GitHub.
2. Open Streamlit Community Cloud.
3. Create a new application and connect the GitHub repository.
4. Select `main.py` as the application entry point.
5. Configure the required API key through the application's secrets settings.

## Author

**ARAME BENI WINNER** · **M01103200**

[GitHub Repository]([https://github.com/beniwinner/CST1510_CW2.git])
Developed for **CST1510**, Middlesex University.

## Acknowledgements

- **Earthquake data:** [United States Geological Survey (USGS) Earthquake API](https://earthquake.usgs.gov/fdsnws/event/1/query).
- **Libraries and frameworks:** [Python](https://www.python.org/), [Streamlit](https://docs.streamlit.io/), [pandas](https://pandas.pydata.org/), [requests](https://docs.python-requests.org/en/latest/), [pytest](https://docs.pytest.org/).
- **Version control:** [Git](https://git-scm.com/) and [GitHub](https://github.com/).
- **Generative AI:** ChatGPT was used for learning support, debugging assistance and documentation guidance.

