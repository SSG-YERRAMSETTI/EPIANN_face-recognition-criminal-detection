"""
handler.py  —  Criminal Database Handler
Reads and writes criminal records to data/Criminal.csv.
"""

import csv
import os

BASE_DIR    = os.path.dirname(os.path.abspath(__file__))
CRIMINAL_DB = os.path.join(BASE_DIR, 'data', 'Criminal.csv')


def insertData(data):
    """Insert a new criminal record into the CSV database."""
    fields = ['Name', "Father's Name", 'Gender', 'DOB', 'Crimes']
    row = [
        data['Name'],
        data["Father's Name"],
        data['Gender'],
        data['DOB(yyyy-mm-dd)'],
        data['Crimes Done']
    ]
    with open(CRIMINAL_DB, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(fields)
        writer.writerow(row)
    print(f'[EPIANN] Record saved for: {data["Name"]}')


def retrieveData(name):
    """
    Look up a person by name in the criminal database.
    Returns (id, record_dict) — both None/empty if not found.
    """
    record_id   = None
    crim_data   = {}

    if not os.path.exists(CRIMINAL_DB):
        print(f'[EPIANN] WARNING: Database not found at {CRIMINAL_DB}')
        return (None, {})

    with open(CRIMINAL_DB, 'r') as csvfile:
        reader = csv.reader(csvfile)
        next(reader, None)  # skip header

        for row in reader:
            if row and row[0].lower() == name.lower():
                record_id = row[0]
                crim_data = {
                    'Name':          row[0],
                    "Father's Name": row[1],
                    'Gender':        row[2],
                    'DOB':           row[3],
                    'Crimes':        row[4],
                }
                break

    if record_id is None:
        print(f'[EPIANN] Person "{name}" not found in criminal database')

    return (record_id, crim_data)
