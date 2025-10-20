import logging

import pandas as pd

from ..utils.preprocess import merge_df_with_customer_data


class PurposeChangesProcessor:
    """
    A class to process and extract details related to purpose and subject changes (Amaç ve Konu Değişikliği)
    from a provided dictionary of outputs.
    """

    def __init__(self, output, df_details):
        """
        Initializes the PurposeChangesProcessor with the necessary data.

        Args:
            output (dict): A dictionary where each key is a company name and the value is a parsed JSON object containing details about the company,
                           including potential changes in the company's purpose and subject.
            df_details (DataFrame): A DataFrame containing additional customer details that will be merged with the results.
        """
        self.output = output
        self.df_details = df_details
        self.logger = logging.getLogger("name")

    def process(self):
        """
        Processes the purpose and subject changes and returns a DataFrame summarizing the results.

        Returns:
            DataFrame: A DataFrame summarizing the purpose and subject changes for each company, including fields such as customer name,
                       old purpose and subject, and new purpose and subject. The DataFrame is merged with the provided customer details
                       for further analysis.
        """
        customer_name = []
        old_goal_and_topic = []
        new_goal_and_topic = []
        dates = []

        for company, data in self.output.items():
            try:
                # data is already a parsed JSON object (list of dictionaries)
                for item in data:
                    date = item.get("date")
                    for comment in item.get("comment", []):
                        topic = comment.get("konu")
                        summary = comment.get("özet")

                        if topic == "Amaç ve Konu Değişikliği":
                            self.logger.info(f"Processing company: {company}")

                            eski_amac_ve_konu = summary.get("eski amaç ve konu", "")
                            yeni_amac_ve_konu = summary.get("yeni amaç ve konu", "")

                            if eski_amac_ve_konu and yeni_amac_ve_konu:
                                customer_name.append(company)
                                old_goal_and_topic.append(eski_amac_ve_konu)
                                new_goal_and_topic.append(yeni_amac_ve_konu)
                                dates.append(date)
                            else:
                                self.logger.warning(
                                    f"Missing 'eski amaç ve konu' or 'yeni amaç ve konu' for company '{company}'."
                                )

            except Exception as e:
                self.logger.error(f"Error processing company '{company}': {e}")
                continue

        df_purpose_change = pd.DataFrame({
            "MÜŞTERİ ADI": customer_name,
            "ESKİ AMAÇ VE KONU": old_goal_and_topic,
            "YENİ AMAÇ VE KONU": new_goal_and_topic,
            "TARİH": dates
        })

        column_order = ['VKN-TCKN', 'MÜŞTERİ ADI', 'ESKİ AMAÇ VE KONU', 'YENİ AMAÇ VE KONU', 'TARİH']
        df_purpose_change = merge_df_with_customer_data(df_purpose_change, self.df_details, column_order)

        return df_purpose_change
