# Network IDS

A research prototype that finds suspicious network traffic with machine learning.

## Features
- Email sign-in with administrator and technician roles
- Upload NetFlow v2 CSV files and review the alerts
- Reports and team management
- Train, compare, activate and restore models

Built with React (Vite), Flask, SQLite and scikit-learn.

## Run it
Get the NF-UNSW-NB15-v2 dataset from the University of Queensland and place it
in a folder named `ids-research` next to this project.

Back end (Windows):

    cd backend
    python -m venv .venv
    .venv\Scripts\activate
    python -m pip install -r requirements.txt
    python train_model.py
    python create_admin.py
    python app.py

Front end, in a second terminal:

    cd frontend
    npm install
    npm run dev

Tests: run `python -m pytest` in `backend`.

## Research results
Random forest, macro F1, trained on one dataset and tested on the other:

| Setting | CIC to UNSW | UNSW to CIC |
| --- | --- | --- |
| No local data | 0.491 | 0.439 |
| 0.5% local data only | 0.947 | 0.974 |

## Limitations
It does not capture live traffic or block attacks. It has only been evaluated on
laboratory datasets and is not ready for production use.