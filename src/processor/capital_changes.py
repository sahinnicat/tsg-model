import logging

import pandas as pd

from ..utils.preprocess import (
    merge_df_with_customer_data,
    calculate_percentages,
    clean_tckn,
    extract_numeric_value
)


class CapitalChangesProcessor:
    """
    A class to process and extract details related to capital changes (Sermaye Değişikliği) from a provided dictionary of outputs.
    """

    def __init__(self, output, df_details):
        """
        Initializes the CapitalChangesProcessor with the necessary data.

        Args:
            output (dict): A dictionary where each key is a company name and the value is a JSON string containing details about the company.
            df_details (DataFrame): A DataFrame containing additional customer details that will be merged with the results.
        """
        self.output = output
        self.df_details = df_details
        self.logger = logging.getLogger("api_logger")

    def process(self):
        customer_name = []
        tckns = []
        name_surname = []
        share = []
        dates = []

        for company, data in self.output.items():
            try:
                # data is already a parsed JSON object
                for item in data:
                    date = item.get("date")
                    for comment in item.get("comment", []):
                        topic = comment.get("konu")
                        summary = comment.get("özet")

                        if topic == "Sermaye Değişikliği":
                            self.logger.info(f"Processing company: {company}")
                            partnership_structure = summary.get("son ortaklık yapısı")
                            if not partnership_structure:
                                self.logger.warning(f"No 'son ortaklık yapısı' found for company '{company}'.")
                                continue

                            for person in partnership_structure:
                                customer_name.append(company)
                                tckns.append(person.get("tckn", ""))
                                name_surname.append(person.get("ad soyad", ""))
                                share.append(person.get("pay", ""))
                                dates.append(date)

            except Exception as e:
                self.logger.error(f"Error processing company '{company}': {e}")
                continue

        # Create DataFrame
        df_capital_change = pd.DataFrame({
            "MÜŞTERİ ADI": customer_name,
            "TCKN": tckns,
            "AD SOYAD": [item.upper() for item in name_surname],
            "PAY": share,
            "DOĞUM TARİHİ": "",
            "NOT": "",
            "TARIH": dates
        })

        # Clean and convert 'PAY' column
        df_capital_change['PAY'] = df_capital_change['PAY'].apply(extract_numeric_value)
        df_capital_change['PAY'] = pd.to_numeric(df_capital_change['PAY'], errors='coerce')
        df_capital_change = df_capital_change[df_capital_change['PAY'].notnull()]
        df_capital_change = df_capital_change[df_capital_change['PAY'] != 0]

        # Calculate percentages
        df_capital_change = df_capital_change.groupby('MÜŞTERİ ADI').apply(calculate_percentages).reset_index(drop=True)
        df_capital_change['TCKN'] = df_capital_change['TCKN'].apply(clean_tckn)

        column_order = ['VKN-TCKN', 'MÜŞTERİ ADI', 'TCKN', 'AD SOYAD', 'PAY', "DOĞUM TARİHİ", "NOT", 'TARIH']
        df_capital_change = merge_df_with_customer_data(df_capital_change, self.df_details, column_order)

        return df_capital_change
