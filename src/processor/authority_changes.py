import logging

import pandas as pd

from ..utils.preprocess import merge_df_with_customer_data, clean_tckn


class AuthorityChangesProcessor:
    """
    A class to process and extract details related to authority changes (Yetkililerde Değişiklik) from a provided dictionary of outputs.
    """

    def __init__(self, output, df_details):
        """
        Initializes the AuthorityChangesProcessor with the necessary data.

        Args:
            output (dict): A dictionary where each key is a company name and the value is a parsed JSON object containing details about the company,
                           including potential changes in authorities.
            df_details (DataFrame): A DataFrame containing additional customer details that will be merged with the results.
        """
        self.output = output
        self.df_details = df_details
        self.logger = logging.getLogger("api_logger")

    def process(self):
        """
        Processes the authority changes and returns a DataFrame summarizing the results.

        Returns:
            DataFrame: A DataFrame summarizing the authority changes for each company, including fields such as customer name,
                       TCKN, name, authority, birth date, and notes. The DataFrame is merged with the provided customer
                       details and cleansed for further analysis.
        """
        customer_name = []
        authorized_tckn = []
        authorized_name_surname = []
        authorization = []
        note = []
        dates = []

        for company, data in self.output.items():
            try:
                # data is already a parsed JSON object (list of dictionaries)
                for item in data:
                    date = item.get("date")
                    for comment in item.get("comment", []):
                        topic = comment.get("konu")
                        summary = comment.get("özet")

                        if topic == "Yetkililerde Değişiklik":
                            self.logger.info(f"Processing company: {company}")

                            # Handle 'eski yetkililer'
                            old_authorizeds = summary.get("eski yetkililer", [])
                            if isinstance(old_authorizeds, dict):  # Convert single dictionary to list
                                old_authorizeds = [old_authorizeds]

                            for old_authorized in old_authorizeds:
                                customer_name.append(company)
                                authorized_tckn.append(old_authorized.get("tckn", ""))
                                authorized_name_surname.append(old_authorized.get("ad soyad", ""))
                                authorization.append(old_authorized.get("yetki", "") + " GOREVI SONA ERMISTIR")
                                note.append("Sistemden silinmesi ricasıyla")
                                dates.append(date)

                            # Handle 'yeni yetkililer'
                            new_authorizeds = summary.get("yeni yetkililer", [])
                            if isinstance(new_authorizeds, dict):  # Convert single dictionary to list
                                new_authorizeds = [new_authorizeds]

                            for new_authorized in new_authorizeds:
                                customer_name.append(company)
                                authorized_tckn.append(new_authorized.get("tckn", ""))
                                authorized_name_surname.append(new_authorized.get("ad soyad", ""))
                                authorization.append(new_authorized.get("yetki", ""))
                                note.append("")
                                dates.append(date)

            except Exception as e:
                self.logger.error(f"Error processing company '{company}': {e}")
                continue

        df_authorized_change = pd.DataFrame({
            "MÜŞTERİ ADI": customer_name,
            "TCKN": authorized_tckn,
            "AD SOYAD": [item.upper() for item in authorized_name_surname],
            "YETKİ": authorization,
            "DOĞUM TARİHİ": "",
            "NOT": note,
            "TARIH": dates
        })

        df_authorized_change['TCKN'] = df_authorized_change['TCKN'].apply(clean_tckn)
        # Fill missing values and convert to string type
        df_authorized_change['AD SOYAD'] = df_authorized_change['AD SOYAD'].fillna('').astype(str)

        df_authorized_change = df_authorized_change[df_authorized_change['AD SOYAD'].str.strip() != '']

        column_order = ['VKN-TCKN', 'MÜŞTERİ ADI', 'TCKN', 'AD SOYAD', 'YETKİ', 'DOĞUM TARİHİ', "NOT" , 'TARIH']
        df_authorized_change = merge_df_with_customer_data(df_authorized_change, self.df_details, column_order)
        return df_authorized_change
