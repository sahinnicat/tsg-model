import json
import pandas as pd

from ..utils.preprocess import (
    merge_df_with_customer_data,
    clean_tckn,
    extract_numeric_value,
    calculate_percentages
)
import logging

class ShareChangesProcessor:
    """
    A class to process and extract details related to shareholding changes (Ortaklıklarda Değişiklik) from a provided dictionary of outputs.
    """

    def __init__(self, output, df_details):
        """
        Initializes the ShareChangesProcessor with the necessary data.

        Args:
            output (dict): A dictionary where each key is a company name and the value is a parsed JSON object containing details about the company.
            df_details (DataFrame): A DataFrame containing additional customer details that will be merged with the results.
        """
        self.output = output
        self.df_details = df_details
        self.logger = logging.getLogger("api_logger")

    def process(self):
        """
        Processes the shareholding changes and returns a DataFrame summarizing the results.

        Returns:
            DataFrame: A DataFrame summarizing the shareholding changes for each company, including fields such as customer name,
                       TCKN, name, share percentage, birth date, and notes. The DataFrame is merged with the provided customer
                       details and cleansed for further analysis.
        """
        customer_name = []
        tckns = []
        name_surname = []
        share = []
        dates = []

        for company, data in self.output.items():
            try:
                # data is already a parsed JSON object (list of dictionaries)
                for item in data:
                    date = item.get("date")
                    for comment in item.get("comment", []):
                        topic = comment.get("konu")
                        summary = comment.get("özet")

                        if topic == "Ortaklıklarda Değişiklik":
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

        df_share_change = pd.DataFrame({
            "MÜŞTERİ ADI": customer_name,
            "TCKN": tckns,
            "AD SOYAD": [item.upper() for item in name_surname],
            "PAY": share,
            "DOĞUM TARİHİ": "",
            "NOT": "",
            "TARIH": dates
        })

        # Clean and convert 'PAY' column
        df_share_change['PAY'] = df_share_change['PAY'].apply(extract_numeric_value)
        df_share_change['PAY'] = pd.to_numeric(df_share_change['PAY'], errors='coerce')
        df_share_change = df_share_change[df_share_change['PAY'].notnull()]
        df_share_change = df_share_change[df_share_change['PAY'] != 0]

        # Calculate percentages
        df_share_change = df_share_change.groupby('MÜŞTERİ ADI').apply(calculate_percentages).reset_index(drop=True)
        df_share_change['TCKN'] = df_share_change['TCKN'].apply(clean_tckn)

        column_order = ['VKN-TCKN', 'MÜŞTERİ ADI', 'TCKN', 'AD SOYAD', 'PAY', 'DOĞUM TARİHİ', "NOT", 'TARIH']
        df_share_change = merge_df_with_customer_data(df_share_change, self.df_details, column_order)
        return df_share_change