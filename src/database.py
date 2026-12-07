import sqlite3
from pathlib import Path
from contextlib import closing
from uuid import uuid4
import os
import hmac
import pandas as pd


DB = Path (__file__).resolve ().parent.parent / "data" / "heritage_collections_community-3.db"

if not DB.exists ():
    raise FileNotFoundError (DB)


# DATABASE CONNECTION

def connect_db ():
    conn = sqlite3.connect (DB)
    conn.execute ("PRAGMA foreign_keys = ON")
    return conn


def run_query (sql, params = ()):
    with closing (connect_db ()) as conn:
        return pd.read_sql_query (sql, conn, params = params)


# READ OPERATIONS

def return_all_items ():
    return run_query ("SELECT * FROM ITEM;")


def return_contributors ():
    return run_query ("SELECT * FROM CONTRIBUTOR;")


# QUERY 1: CATEGORY COUNTS AND PERCENTAGES

def category_count ():
    query = """
        SELECT Category,
               COUNT (*) AS Category_Count,
               ROUND (COUNT (*) * 100.0 /
                   (SELECT COUNT (*) FROM ITEM), 2) AS Percentage
        FROM ITEM
        GROUP BY Category;
    """
    return run_query (query)


# QUERY 2: CONTRIBUTOR ANALYTICS

def contributor_count ():
    query = """
        SELECT c.Contributor_ID, c.Name,
               COUNT (i.Item_ID) AS Total_Contributions,

               SUM (CASE WHEN LOWER (i.Category)
                   IN ('photograph', 'photographs')
                   THEN 1 ELSE 0 END) AS Photographs,

               SUM (CASE WHEN LOWER (i.Category)
                   IN ('artifact', 'artifacts')
                   THEN 1 ELSE 0 END) AS Artifacts,

               SUM (CASE WHEN LOWER (i.Category)
                   IN ('oral history', 'oral histories')
                   THEN 1 ELSE 0 END) AS Oral_Histories

        FROM CONTRIBUTOR c
        LEFT JOIN ITEM i
            ON c.Contributor_ID = i.Contributor_ID

        GROUP BY c.Contributor_ID, c.Name
        ORDER BY Total_Contributions DESC;
    """
    return run_query (query)


# QUERY 3: DATE RANGE ANALYTICS

def items_by_date (start_date, end_date):
    query = """
        SELECT *
        FROM ITEM
        WHERE DATE (Date_Contributed)
            BETWEEN DATE (?) AND DATE (?)
        ORDER BY Date_Contributed;
    """
    return run_query (query, (start_date, end_date))


def categories_by_date (start_date, end_date):
    query = """
        SELECT Category, COUNT (*) AS Category_Count
        FROM ITEM
        WHERE DATE (Date_Contributed)
            BETWEEN DATE (?) AND DATE (?)
        GROUP BY Category;
    """
    return run_query (query, (start_date, end_date))


# UNIQUE IDENTIFIER GENERATION

def generate_id (conn, table, column):
    schema = conn.execute (
        f"PRAGMA table_info ({table})"
    ).fetchall ()

    for field in schema:
        if field[1] == column:

            # SQLite generates integer primary keys
            if field[2].upper () == "INTEGER" and field[5]:
                return None

    # Generate a unique identifier for text-based keys
    return uuid4 ().hex


# SUBTYPE ENTITIES

def category_type (category):
    category = category.lower ().strip ()

    if category in ("photograph", "photographs"):
        return "PHOTOGRAPH"

    if category in ("artifact", "artifacts"):
        return "ARTIFACT"

    if category in ("oral history", "oral histories"):
        return "ORAL_HISTORY"

    raise ValueError ("Invalid category.")


def insert_subtype (conn, item_id, category, details):
    table = category_type (category)

    if table == "PHOTOGRAPH":
        conn.execute ("""
            INSERT INTO PHOTOGRAPH (Item_ID, Photo_Type)
            VALUES (?, ?)
        """, (item_id, details["Photo_Type"]))

    elif table == "ARTIFACT":
        conn.execute ("""
            INSERT INTO ARTIFACT (Item_ID, Artifact_Type, Material)
            VALUES (?, ?, ?)
        """, (
            item_id,
            details["Artifact_Type"],
            details["Material"]
        ))

    elif table == "ORAL_HISTORY":
        conn.execute ("""
            INSERT INTO ORAL_HISTORY (Item_ID, Medium, Duration)
            VALUES (?, ?, ?)
        """, (
            item_id,
            details["Medium"],
            details["Duration"]
        ))


def return_subtype (item_id, category):
    table = category_type (category)

    return run_query (
        f"SELECT * FROM {table} WHERE Item_ID = ?",
        (item_id,)
    )


def delete_subtype (conn, item_id):
    for table in ("PHOTOGRAPH", "ARTIFACT", "ORAL_HISTORY"):
        conn.execute (
            f"DELETE FROM {table} WHERE Item_ID = ?",
            (item_id,)
        )


# CREATE OPERATIONS

def add_item (
    description, category, item_date,
    item_location, contributor_id,
    date_contributed, details
):
    with closing (connect_db ()) as conn, conn:

        item_id = generate_id (conn, "ITEM", "Item_ID")

        cursor = conn.execute ("""
            INSERT INTO ITEM (
                Item_ID, Description, Category,
                Item_Date, Item_Location,
                Contributor_ID, Date_Contributed
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            item_id, description, category,
            item_date, item_location,
            contributor_id, date_contributed
        ))

        if item_id is None:
            item_id = cursor.lastrowid

        insert_subtype (conn, item_id, category, details)

        return item_id


def add_contributor (name, email, address, phone):
    with closing (connect_db ()) as conn, conn:

        contributor_id = generate_id (
            conn, "CONTRIBUTOR", "Contributor_ID"
        )

        cursor = conn.execute ("""
            INSERT INTO CONTRIBUTOR (
                Contributor_ID, Name, Email, Address, Phone
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            contributor_id, name, email, address, phone
        ))

        if contributor_id is None:
            contributor_id = cursor.lastrowid

        return contributor_id


# UPDATE OPERATION

def update_item (
    item_id, description, category,
    item_date, item_location,
    contributor_id, date_contributed, details
):
    with closing (connect_db ()) as conn, conn:

        cursor = conn.execute ("""
            UPDATE ITEM
            SET Description = ?,
                Category = ?,
                Item_Date = ?,
                Item_Location = ?,
                Contributor_ID = ?,
                Date_Contributed = ?
            WHERE Item_ID = ?
        """, (
            description, category,
            item_date, item_location,
            contributor_id, date_contributed,
            item_id
        ))

        if cursor.rowcount == 0:
            raise ValueError ("Item does not exist.")

        # Replace subtype information
        delete_subtype (conn, item_id)
        insert_subtype (conn, item_id, category, details)


# AUTHENTICATION

def authenticate (password):
    expected = os.getenv ("ARCHIVE_ADMIN_PASSWORD")

    if not expected:
        return False

    return hmac.compare_digest (
        password.encode (), expected.encode ()
    )


# DELETE OPERATION

def delete_item (item_id, password):
    if not authenticate (password):
        raise PermissionError ("Invalid administrator password.")

    with closing (connect_db ()) as conn, conn:

        # Delete child records before parent record
        delete_subtype (conn, item_id)

        cursor = conn.execute ("""
            DELETE FROM ITEM
            WHERE Item_ID = ?
        """, (item_id,))

        if cursor.rowcount == 0:
            raise ValueError ("Item does not exist.")
