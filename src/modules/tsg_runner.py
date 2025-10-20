import logging
import os
from io import BytesIO

import pandas as pd
from smbclient import open_file

from ..gpt.gpt_commenter import GPTCommenter
from ..modules.config_loader import ConfigLoader
from ..processor.address_changes import AddressChangesProcessor
from ..processor.authority_changes import AuthorityChangesProcessor
from ..processor.capital_changes import CapitalChangesProcessor
from ..processor.document import DocumentProcessor
from ..processor.other_changes import OtherChangesProcessor
from ..processor.purpose_changes import PurposeChangesProcessor
from ..processor.share_changes import ShareChangesProcessor
from ..processor.title_changes import TitleChangesProcessor
from ..utils.preprocess import filter_latest_comments_by_topic



class TSGRunner:
    def __init__(self):
        self.config = ConfigLoader.load_config()
        self.logger = logging.getLogger("api_logger")

    def process_documents(self, doc_type):
        processor = DocumentProcessor(
            poppler_path=self.config["tesseract"]["POPPLER_PATH"],
            smb_server=self.config["smb_server"]["SERVER_NAME"],
            smb_username=self.config["smb_server"]["USERNAME"],
            smb_password=self.config["smb_server"]["PASSWORD"],
            doc_type=doc_type,
            rpa_path=self.config["smb_server"]["RPA_PATH"],
            specific_date='',
        )

        df_details, blocks, date, text = processor.process_documents(
            share_name=self.config["smb_server"]["SHARE_NAME"],
        )
        return df_details, blocks, date, text

    def comment_with_gpt(self, doc_type, blocks):
        gptcommenter = GPTCommenter(doc_type=doc_type)
        output = gptcommenter.process_blocks(blocks)
        filtered_output = filter_latest_comments_by_topic(output)
        return filtered_output

    def process_capital(self, output, df_details):
        processor = CapitalChangesProcessor(output, df_details)
        df_capital_change = processor.process()
        return df_capital_change

    def process_address(self, output, df_details, doc_type):
        processor = AddressChangesProcessor(output, df_details, doc_type)
        df_address_change = processor.process()
        return df_address_change

    def process_share(self, output, df_details):
        processor = ShareChangesProcessor(output, df_details)
        df_share_change = processor.process()
        return df_share_change

    def process_authority(self, output, df_details):
        processor = AuthorityChangesProcessor(output, df_details)
        df_authority_change = processor.process()
        return df_authority_change

    def process_other(self, output, df_details, df_capital_change, df_adress_change, df_authorized_change,
                      df_title_change, df_purpose_change, df_share_change):
        processor = OtherChangesProcessor(output, df_details, df_capital_change, df_adress_change,
                                          df_authorized_change, df_title_change, df_purpose_change,
                                          df_share_change)
        df_other_change = processor.process()
        return df_other_change

    def process_purpose(self, output, df_details):
        processor = PurposeChangesProcessor(output, df_details)
        df_purpose_change = processor.process()
        return df_purpose_change

    def process_title(self, output, df_details):
        processor = TitleChangesProcessor(output, df_details)
        df_title_change = processor.process()
        return df_title_change

    def process_all(self, doc_type, output, df_details):
        df_capital_change = self.process_capital(output, df_details)
        df_address_change = self.process_address(output, df_details, doc_type)
        df_share_change = self.process_share(output, df_details)
        df_authority_change = self.process_authority(output, df_details)
        df_purpose_change = self.process_purpose(output, df_details)
        df_title_change = self.process_title(output, df_details)

        df_other_change = self.process_other(output, df_details, df_capital_change, df_address_change,
                                             df_authority_change, df_title_change, df_purpose_change, df_share_change)

        dfs = {
            "Diğer": df_other_change,
            "Sermaye Değişikliği": df_capital_change,
            "Adres Değişikliği": df_address_change,
            "Yetkililerde Değişiklik": df_authority_change,
            "Unvan Değişikliği": df_title_change,
            "Amaç ve Konu Değişikliği": df_purpose_change,
            "Ortaklıklarda Değişiklik": df_share_change
        }

        return dfs

    def write_txt(self, date, output, doc_type):
        txt_filename = f'TSG_{date}_{doc_type}_gpt_comment.txt'
        smb_folder_path = fr"\\{self.config['smb_server']['SERVER_NAME']}\{self.config['smb_server']['SHARE_NAME']}\{self.config['smb_server']['RPA_PATH']}{date}\{doc_type}"
        remote_txt_path = os.path.join(smb_folder_path, txt_filename)

        # Convert dictionary to string format and save as txt
        dict_content = '\n'.join([f'{key}: {value}' for key, value in output.items()])

        # Save the text file to the remote directory
        with open_file(remote_txt_path, mode='w') as remote_file:
            remote_file.write(dict_content)

    def write_excel(self, date, dfs, doc_type):
        assert all(isinstance(df, pd.DataFrame) for df in dfs.values()), "Not all items in dfs are DataFrames"
        self.logger.info(f"Writing Excel for date {date}, doc_type {doc_type}")

        folder_path = fr"{self.config['smb_server']['RPA_PATH']}{date}"
        smb_folder_path = fr"\\{self.config['smb_server']['SERVER_NAME']}\{self.config['smb_server']['SHARE_NAME']}\{folder_path}\{doc_type}"
        filename = f'TSG_{date}_{doc_type}.xlsx'

        excel_buffer = BytesIO()
        with pd.ExcelWriter(excel_buffer, engine='xlsxwriter') as writer:
            for sheet_name, df in dfs.items():
                df.to_excel(writer, sheet_name=sheet_name, index=False)
        excel_buffer.seek(0)  # Move the buffer's position to the start

        remote_excel_path = os.path.join(smb_folder_path, filename)
        # Upload the Excel file to the remote directory from the in-memory buffer
        with open_file(remote_excel_path, mode='wb') as remote_file:
            remote_file.write(excel_buffer.read())
        
    def run_tsg(self, write=True):
        for doc_type in ["Satıcı", "Tüketici"]:
            try:
                df_details, blocks, date, text = self.process_documents(doc_type)
                output = self.comment_with_gpt(doc_type, blocks)
                dfs = self.process_all(doc_type, output, df_details)

                if write:
                    self.write_txt(date, output, doc_type)
                    self.write_excel(date, dfs, doc_type)
            except Exception as e:
                logging.error(f"Error processing {doc_type.lower()} documents: {e}")
                raise e

        return {"response": "Files saved successfully."}