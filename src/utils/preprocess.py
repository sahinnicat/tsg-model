import re
from datetime import datetime
import pandas as pd

def clean_tckn(tckn):
    """
    Cleans the given TCKN (tax identification number) by removing any non-numeric characters except '*'.
    
    Args:
        tckn (str): The TCKN to be cleaned.
        
    Returns:
        str: The cleaned TCKN containing only numeric characters and '*'.
             If the cleaned TCKN contains any characters other than digits or '*', returns an empty string.
    """
    # Remove any non-numeric characters except '*'
    cleaned_tckn = re.sub(r'[^0-9*]', '', tckn)
    # If the result is not purely numeric or '*', set it to an empty string
    if not cleaned_tckn.isdigit() and '*' not in cleaned_tckn:
        return ''
    return cleaned_tckn


def calculate_percentages(group):
    """
    Calculates the percentage of 'PAY' for each entry within the same 'MÜŞTERİ ADI' group.
    
    Args:
        group (pandas.DataFrame): The DataFrame group containing 'PAY' and 'MÜŞTERİ ADI' columns.
        
    Returns:
        pandas.DataFrame: The updated DataFrame group with 'PAY' values converted to percentages.
                          If there is only one entry in the group, its 'PAY' is set to 100.
    """
    total_pay = group['PAY'].sum()
    if len(group) == 1:
        group['PAY'] = 100
    else:
        group['PAY'] = (group['PAY'] / total_pay) * 100
    return group


def clean_json_str(topic):
    """
    Extract and clean a JSON string from a given text string.

    This function locates a JSON object embedded within a larger string, beginning 
    with the substring 'özet: '. It then cleans the string to ensure that only the 
    JSON object remains, removing any extraneous characters before the first '{' 
    and after the closing '}'.

    Parameters:
    - topic (str): The string containing the JSON object.

    Returns:
    - str: A cleaned string containing only the JSON object.
    """

    # Find the start index of the JSON string after the specified prefix 'özet: '
    json_str_start = topic.find('özet: ') + len('özet: ')
    json_str = topic[json_str_start:]

    # Remove any characters before the first '{' (assumes JSON starts with '{')
    json_str = re.sub(r'^[^{]*', '', json_str)

    # Remove any trailing characters after the closing '}'
    json_str = re.sub(r'(?<=\})[^}]*$', '', json_str)

    return json_str


def merge_df_with_customer_data(df, df_details, column_order):
    """
    Merges two DataFrames based on customer names, modifies column names,
    removes unnecessary columns, and rearranges the columns as specified.

    Parameters:
    - df (pd.DataFrame): The main DataFrame that contains customer data including 'MÜŞTERİ ADI'.
    - df_details (pd.DataFrame): The DataFrame with detailed customer information that includes 'name' and 'vkn'.
    - column_order (list): A list specifying the desired order of the columns in the final DataFrame.

    Returns:
    - pd.DataFrame: The merged DataFrame with updated column names, removed columns, and reordered columns.

    The function performs the following operations:
    1. Merges `df` with `df_details` on the columns 'MÜŞTERİ ADI' and 'name' using a left join. This incorporates all rows from `df` and the matched rows from `df_details`.
    2. Renames the 'vkn' column in the merged DataFrame to 'VKN-TCKN' to standardize the column names.
    3. Drops the 'name' column post-merge as it becomes redundant after merging.
    4. Reorders the columns of the DataFrame according to the `column_order` list to align with the desired DataFrame structure.
    """
    # Merge the DataFrames on 'MÜŞTERİ ADI' and 'name'
    df = pd.merge(df, df_details[['name', 'vkn']], left_on='MÜŞTERİ ADI', right_on='name', how='left')

    # Rename 'vkn' to 'VKN-TCKN'
    df.rename(columns={'vkn': 'VKN-TCKN'}, inplace=True)

    # Remove the redundant 'name' column
    df.drop(columns=['name'], inplace=True)

    # Reorder columns based on the provided list
    df = df[column_order]

    return df


def extract_numeric_value(pay_str):
    """
    Extracts numeric value from the 'pay' string.

    Args:
        pay_str (str): The 'pay' string containing the amount.

    Returns:
        float: The numeric value extracted from the string.
    """
    import re
    # Remove any non-numeric characters except for decimal point
    pay_str = pay_str.replace(',', '').replace(' ', '')  # Remove commas and spaces
    pay_str = pay_str.replace('TL', '').strip()  # Remove currency symbol if present
    matches = re.findall(r'\d+\.\d+|\d+', pay_str)
    if matches:
        # Convert the first numeric match to float
        return float(matches[0])
    else:
        return None

# Extract İlçe and İl from the ADRES column
def extract_ilce_il(address):
    if "/" in address:
        parts = address.split("/")
        ilce = parts[-2].split()[-1].strip() if len(parts) > 1 else ""
        il = parts[-1].split()[0].strip() if len(parts) > 1 else ""
    else:
        ilce = " "
        il = " "
    return ilce, il

import re
from datetime import datetime

def _parse_date(value):
    if isinstance(value, datetime):
        return value
    if not value:
        return datetime.min
    for fmt in ("%d.%m.%Y", "%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d %m %Y"):
        try:
            return datetime.strptime(str(value), fmt)
        except ValueError:
            pass
    # last resort: try to extract dd.mm.yyyy anywhere in the string
    m = re.search(r"\b(\d{2})[.\-/](\d{2})[.\-/](\d{4})\b", str(value))
    if m:
        d, mth, y = map(int, m.groups())
        try:
            return datetime(y, mth, d)
        except ValueError:
            return datetime.min
    return datetime.min


def filter_latest_comments_by_topic(data):
    """
    Keeps most recent comment per unique 'konu' for each firm.
    Each output item: {'date': <original date str>, 'comment': [<comment dict>]}
    """
    output = {}

    for firm, entries in (data or {}).items():
        topic_to_latest_entry = {}

        if not isinstance(entries, list):
            entries = [entries]

        for entry in entries:
            if not isinstance(entry, dict):
                continue

            date_str = entry.get("date")
            date_obj = _parse_date(date_str)

            for comment in entry.get("comment", []):
                topic = comment.get("konu")
                if not topic:
                    continue

                prev = topic_to_latest_entry.get(topic)
                if (prev is None) or (date_obj > prev["_date_obj"]):
                    topic_to_latest_entry[topic] = {
                        "date": date_str if date_str else "",
                        "comment": [comment],
                        "_date_obj": date_obj,
                    }

        final_entries = []
        for v in topic_to_latest_entry.values():
            v.pop("_date_obj", None)
            final_entries.append(v)

        output[firm] = final_entries

    return output
