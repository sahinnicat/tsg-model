import pandas as pd
from ..utils.preprocess import merge_df_with_customer_data
import logging


class OtherChangesProcessor:
    """
    A class to process and extract details related to changes not covered by the specified topics
    (Sermaye Değişikliği, Adres Değişikliği, Yetkililerde Değişiklik, Unvan Değişikliği,
    Amaç ve Konu Değişikliği, Ortaklıklarda Değişiklik) or marked as "Diğer" (Other).
    """

    def __init__(self, output, df_details, df_capital_change, df_adress_change,
                 df_authorized_change, df_title_change, df_purpose_change, df_share_change):
        """
        Initializes the OtherChangesProcessor with the necessary data.

        Args:
            output (dict): A dictionary where each key is a company name and the value is a parsed JSON object containing details about the company.
            df_details (DataFrame): A DataFrame containing additional customer details that will be merged with the results.
            df_capital_change (DataFrame): A DataFrame containing details about capital changes.
            df_adress_change (DataFrame): A DataFrame containing details about address changes.
            df_authorized_change (DataFrame): A DataFrame containing details about authority changes.
            df_title_change (DataFrame): A DataFrame containing details about title changes.
            df_purpose_change (DataFrame): A DataFrame containing details about purpose and subject changes.
            df_share_change (DataFrame): A DataFrame containing details about shareholding changes.
        """
        self.output = output
        self.df_details = df_details
        self.processed_topics = [
            "Sermaye Değişikliği",
            "Adres Değişikliği",
            "Yetkililerde Değişiklik",
            "Unvan Değişikliği",
            "Amaç ve Konu Değişikliği",
            "Ortaklıklarda Değişiklik"
        ]
        self.company_topic_pairs = self.get_company_topic_pairs(df_capital_change, df_adress_change,
                                                                df_authorized_change, df_title_change,
                                                                df_purpose_change, df_share_change)
        self.logger = logging.getLogger("api_logger")

    def get_company_topic_pairs(self, *dfs):
        """
        Creates a set of (company, topic) pairs that have already been processed.

        Args:
            *dfs: Variable length list of DataFrames containing processed topics.

        Returns:
            set: A set of tuples (company_name, topic_name) representing processed company-topic pairs.
        """
        pairs = set()
        for df, topic in zip(dfs, self.processed_topics):
            if df is not None and not df.empty:
                for company in df["MÜŞTERİ ADI"].unique():
                    company = company.strip()
                    pairs.add((company, topic))
        return pairs

    def process(self):
        """
        Processes the entries in the output that are not covered by the specified changes or are marked as "Diğer" (Other),
        and returns a DataFrame summarizing these other changes.

        Returns:
            DataFrame: A DataFrame summarizing the entries in the output that are not covered by the specified DataFrames
                       or are categorized as "Diğer" (Other). The DataFrame is merged with the provided customer details for further analysis.
        """
        other_entries = []

        for company, data in self.output.items():
            company = company.strip()

            try:
                # data is a list of topic dictionaries
                for item in data:
                    date = item.get("date")
                    for comment in item.get("comment", []):
                        topic_name = comment.get("konu")
                        summary = comment.get("özet")

                        if (company, topic_name) in self.company_topic_pairs:
                            continue  # Skip already processed topics

                        if topic_name not in self.processed_topics or topic_name == "Diğer":
                            self.logger.info(f"Processing other topic '{topic_name}' for company: {company}")
                            self.logger.info(summary)

                            if isinstance(summary, dict):
                                summary_text = ', '.join(f"{key}: {value}" for key, value in summary.items())
                            else:
                                summary_text = str(summary)

                            other_entries.append({
                                "MÜŞTERİ ADI": company,
                                "KONU": topic_name,
                                "ÖZET": summary_text,
                                "TARİH": date
                            })

            except Exception as e:
                self.logger.error(f"Error processing company '{company}': {e}")
                continue

        df_other = pd.DataFrame(other_entries, columns=["MÜŞTERİ ADI", "KONU", "ÖZET", "TARİH"])

        # Merge with customer details
        column_order = ['VKN-TCKN', 'MÜŞTERİ ADI', 'KONU', 'ÖZET', 'TARİH']
        df_other = merge_df_with_customer_data(df_other, self.df_details, column_order)

        return df_other