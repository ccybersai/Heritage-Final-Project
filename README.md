# Heritage-Final-Project

## Project Structure
```text
Heritage-Final-Project/
├── data/
│   └── heritage_collections_community.db
├── docs/
│   ├── heritage_collections.pptx
│   └── db_final_project.docx
├── src/
│   ├── database.py
│   └── main.py
├── tests/
├── README.md
├── requirements.txt
```

## Setup Instructions
Ensure heritage_app.py and heritage_collections_community.db are located in the same folder on your computer.

Verify that Python 3 is installed. No extra packages are needed because the app uses Python's built-in sqlite3 module.

From the src/ directory, configure your administrator password using the following command:
```python
export ARCHIVE_ADMIN_PASSWORD="choose-your-password"
```

Then run: 
```python 
python3 -m streamlit run frontend.py
```

Use the numbered menu in the terminal to add, view, search, update, or delete records, generate reports, or exit.

This project manages records for the Community Heritage Collections database across five tables: CONTRIBUTOR, ITEM, PHOTOGRAPH, ARTIFACT, and ORAL_HISTORY. Contributors can donate items across three categories (Photograph, Artifact, and Oral_History).

Files included: 
heritage_collections_community.db - SQLite database containing the tables and sample records.

schema.sql - SQL table creation script with primary keys, foreign keys, and category check constraints.

seed_data.sql - Sample INSERT statements populating contributors, items, photographs, artifacts, and oral histories.

queries.sql - Collection of SELECT queries for viewing records, filtering, aggregating, joining tables, and generating reports.

heritage_app.py - Menu-driven Python sqlite3 application supporting record creation, viewing, searching, updating, deletion, and report generation.