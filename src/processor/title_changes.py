import logging

import pandas as pd

from ..utils.preprocess import merge_df_with_customer_data


class TitleChangesProcessor:
    """
    A class to process and extract details related to title changes (Unvan Değişikliği) from a provided dictionary of outputs.
    """

    def __init__(self, output, df_details):
        """
        Initializes the TitleChangesProcessor with the necessary data.

        Args:
            output (dict): A dictionary where each key is a company name and the value is a parsed JSON object containing details about the company,
                           including potential title changes.
            df_details (DataFrame): A DataFrame containing additional customer details that will be merged with the results.
        """
        self.output = output
        self.df_details = df_details
        self.logger = logging.getLogger("api_logger")

    def process(self):
        """
        Processes the title changes and returns a DataFrame summarizing the results.

        Returns:
            DataFrame: A DataFrame summarizing the title changes for each company, including fields such as customer name,
                       old title, and new title. The DataFrame is merged with the provided customer details for further analysis.
        """
        customer_name = []
        old_title = []
        new_title = []
        dates = []

        for company, data in self.output.items():
            try:
                # data is already a parsed JSON object (list of dictionaries)
                for item in data:
                    date = item.get("date")
                    for comment in item.get("comment", []):
                        topic = comment.get("konu")
                        summary = comment.get("özet")

                        if topic == "Unvan Değişikliği":
                            self.logger.info(f"Processing company: {company}")

                            eski_unvan = summary.get("eski unvan", "")
                            yeni_unvan = summary.get("yeni unvan", "")

                            if eski_unvan and yeni_unvan:
                                customer_name.append(company)
                                old_title.append(eski_unvan)
                                new_title.append(yeni_unvan)
                                dates.append(date)
                            else:
                                self.logger.warning(f"Missing 'eski unvan' or 'yeni unvan' for company '{company}'.")

            except Exception as e:
                self.logger.error(f"Error processing company '{company}': {e}")
                continue

        df_title_change = pd.DataFrame({
            "MÜŞTERİ ADI": customer_name,
            "ESKİ UNVAN": old_title,
            "YENİ UNVAN": new_title,
            "TARİH": dates
        })

        column_order = ['VKN-TCKN', 'MÜŞTERİ ADI', 'ESKİ UNVAN', 'YENİ UNVAN', 'TARİH']
        df_title_change = merge_df_with_customer_data(df_title_change, self.df_details, column_order)
        return df_title_change
