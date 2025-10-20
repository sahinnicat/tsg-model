import logging
import pandas as pd

from ..utils.preprocess import merge_df_with_customer_data, extract_ilce_il

class AddressChangesProcessor:
    """
    A class to process and extract details related to address changes (Adres Değişikliği) from a provided dictionary of outputs.
    """

    def __init__(self, output, df_details, doc_type=None):
        """
        Initializes the AddressChangesProcessor with the necessary data.

        Args:
            output (dict): A dictionary where each key is a company name and the value is a parsed JSON object containing details about the company.
            df_details (DataFrame): A DataFrame containing additional customer details that will be merged with the results.
            doc_type (str): Optional document type ('Tüketici' or 'Satıcı').
        """
        self.output = output
        self.df_details = df_details
        self.doc_type = doc_type
        self.logger = logging.getLogger("api_logger")

    def process(self):
        """
        Processes the address changes and returns a DataFrame summarizing the results.

        Returns:
            DataFrame: A DataFrame summarizing the address changes for each company, merged with customer details.
        """
        customer_name = []
        new_address = []
        dates = []

        for company, entries in self.output.items():
            try:
                for item in entries:
                    date = item.get("date")
                    for comment in item.get("comment", []):
                        topic = comment.get("konu")
                        summary = comment.get("özet")

                        if topic == "Adres Değişikliği":
                            self.logger.info(f"Processing company: {company}")
                            yeni_adres = summary.get("yeni adres")
                            if yeni_adres:
                                customer_name.append(company)
                                new_address.append(yeni_adres)
                                dates.append(date)
                            else:
                                self.logger.warning(f"No 'yeni adres' found for company '{company}'.")

            except Exception as e:
                self.logger.error(f"Error processing company '{company}': {e}")
                continue

        if not customer_name:
            self.logger.warning("No address changes found. Returning an empty DataFrame.")
            return pd.DataFrame(columns=["MÜŞTERİ ADI", "ADRES", "TARIH"])

        new_address = [addr.upper() for addr in new_address]

        df_address_change = pd.DataFrame({
            "MÜŞTERİ ADI": customer_name,
            "ADRES": new_address,
            "TARIH": dates
        })

        if self.doc_type == "Tüketici":
            column_order = ['VKN-TCKN', 'MÜŞTERİ ADI', 'ADRES', 'TARIH']
            df_address_change = merge_df_with_customer_data(df_address_change, self.df_details, column_order)

        elif self.doc_type == "Satıcı":
            tuples = df_address_change['ADRES'].apply(extract_ilce_il).tolist()
            df_il = pd.DataFrame(tuples, columns=['İLÇE', 'İL'], index=df_address_change.index)
            df_address_change = pd.concat([df_address_change, df_il], axis=1)

            column_order = ['VKN-TCKN', 'MÜŞTERİ ADI', 'ADRES', 'İLÇE', 'İL', 'TARIH']
            df_address_change = merge_df_with_customer_data(df_address_change, self.df_details, column_order)

        return df_address_change
