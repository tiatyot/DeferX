import re
import pandas as pd
from dateutil import parser

def extract_dates(text):
    date_matches = re.findall(
        r'\d{1,2}[-/\s][A-Za-z]{3,9}[-/\s]\d{2,4}|\d{1,2}[-/]\d{1,2}[-/]\d{2,4}',
        str(text)
    )
    parsed_dates = []

    for d in date_matches:
        try:
            parsed_dates.append(parser.parse(d, dayfirst=True))
        except:
            pass

    if len(parsed_dates) >= 2:
        return pd.Series([parsed_dates[0].date(), parsed_dates[1].date()])
    elif len(parsed_dates) == 1:
        return pd.Series([parsed_dates[0].date(), None])
    else:
        return pd.Series([None, None])


def safe_float(x):
    try:
        return float(str(x).replace(",", "").strip())
    except:
        return None


def try_parse_date(x):
    try:
        return parser.parse(str(x), dayfirst=True)
    except:
        return pd.NaT