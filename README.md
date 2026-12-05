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
This project manages records for the Community Heritage Collections database across five tables: CONTRIBUTOR, ITEM, PHOTOGRAPH, ARTIFACT, and ORAL_HISTORY. Contributors can donate items across three categories (Photograph, Artifact, and Oral_History), each with category-specific details.

Files included: 
heritage_collections_community.db - SQLite database containing the tables and sample records.

schema.sql - SQL table creation script with primary keys, foreign keys, and category check constraints.

seed_data.sql - Sample INSERT statements populating contributors, items, photographs, artifacts, and oral histories.

queries.sql - Collection of SELECT queries for viewing records, filtering, aggregating, joining tables, and generating reports.

heritage_app.py - Menu-driven Python sqlite3 application supporting record creation, viewing, searching, updating, deletion, and report generation.

Set Up Instructions:
Put heritage_app.py and heritage_collections_community.db in the same folder on your computer.

Make sure Python 3 is installed. No extra packages are needed because the app uses Python's built-in sqlite3 module.

How To Launch:
Open your terminal or command prompt and go to the folder where heritage_app.py is saved.

Run the command: python heritage_app.py 

Use the numbered menu in the terminal to add, view, search, update, or delete records, generate reports, or exit.
