import datetime
import logging
import os
import re

import pandas as pd
import pytesseract
import unicodedata
from pdf2image import convert_from_bytes
from smbclient import open_file, register_session, listdir


class DocumentProcessor:
    """
    A class to process documents stored on an SMB server, specifically PDF files, by extracting and parsing
    their content and metadata.

    Attributes:
        poppler_path (str): The file path to the poppler utility, used by pdf2image for converting PDFs to images.
        smb_server (str): The name or IP address of the SMB server.
        smb_username (str): The username used for authentication with the SMB server.
        smb_password (str): The password used for authentication with the SMB server.
        type (str): The type of documents to process, defaulting to 'Tüketici'.
        rpa_path (str): The folder path on the SMB server constructed using `rpa_date`.
    """

    def __init__(self, poppler_path, smb_server, smb_username, smb_password, rpa_path, doc_type='Tüketici',
                 specific_date=''):
        """
        Initializes the DocumentProcessor with the necessary configurations for accessing the SMB server and processing documents.

        Args:
            poppler_path (str): The file path to the poppler utility.
            smb_server (str): The SMB server name or IP address.
            smb_username (str): The SMB server username.
            smb_password (str): The SMB server password.
            rpa_path (str): The base path on the SMB server. Default: 'Ortak\\\\IT&Risk\\\\TSG\\\\'
            type (str, optional): The document type to filter and process, default is 'Tüketici'.
        """
        self.poppler_path = poppler_path
        self.smb_server = smb_server
        self.smb_username = smb_username
        self.smb_password = smb_password
        self.doc_type = doc_type
        self.rpa_path = rpa_path
        self.specific_date = specific_date
        self.logger = logging.getLogger("api_logger")

        # Register the SMB session
        register_session(self.smb_server, username=self.smb_username, password=self.smb_password)

    def get_latest_folder(self, share_name):
        """
        Retrieves the name of the latest folder based on date from the SMB server.

        Args:
            share_name (str): The name of the share on the SMB server.

        Returns:
            str: The name of the latest folder (formatted as 'DDMMYYYY').
        """
        smb_base_path = fr"\\{self.smb_server}\{share_name}\{self.rpa_path}"
        folders = listdir(smb_base_path, username=self.smb_username, password=self.smb_password)

        # Filter only folders that match the date format 'DDMMYYYY'
        date_folders = [folder for folder in folders if re.match(r'\d{8}', folder)]

        # Sort folders by date and return the latest one
        latest_folder = max(date_folders, key=lambda d: datetime.datetime.strptime(d, '%d%m%Y'))
        self.logger.info(f'Latest folder: {latest_folder}')
        return latest_folder

    def parse_filename(self, filename):
        """
        Parses the given filename to extract the name, date, and VKN (tax identification number).

        Args:
            filename (str): The filename to be parsed. Expected to follow the format '<type>-DD.MM.YYYY-VKN-Name.pdf'.

        Returns:
            dict or None: A dictionary with keys 'name', 'date', and 'vkn' if the filename matches the expected format.
                          Returns None if the filename does not match the expected format.
        """
        filename = unicodedata.normalize('NFKC', filename)
        type_normalized = unicodedata.normalize('NFKC', self.doc_type)
        type_escaped = re.escape(type_normalized)
        pattern = fr'{type_escaped}-(\d{{2}}\.\d{{2}}\.\d{{4}})-(\d+)-(.*)\.pdf'
        match = re.match(pattern, filename)
        if match:
            date, vkn, raw_name = match.groups()
            name = unicodedata.normalize('NFKC', raw_name)
            self.logger.info(name)
            return {
                'name': name,
                'date': date,
                'vkn': vkn
            }
        return None

    def extract_text_from_pdf(self, pdf_bytes):
        """
        Extracts text from a PDF file with a two-column layout using OCR (Optical Character Recognition).

        Args:
            pdf_bytes (bytes): The bytes of the PDF file.

        Returns:
            str: The extracted text from the PDF.
        """
        images = convert_from_bytes(pdf_bytes, poppler_path=self.poppler_path)
        text = ""
        for image in images:
            width, height = image.size
            column_width = width // 2
            left_column = image.crop((0, 0, column_width, height))
            right_column = image.crop((column_width, 0, width, height))
            config = '--psm 4'
            text += pytesseract.image_to_string(left_column, lang='tur', config=config)
            text += pytesseract.image_to_string(right_column, lang='tur', config=config)
        self.logger.info('extracted text')
        return text

    def extract_texts_from_pdfs_on_smb(self, share_name):
        """
        Extracts text from all PDF files in a specified folder on an SMB server, parsing the filename for metadata.

        Args:
            share_name (str): The name of the share on the SMB server.

        Returns:
            list: A list of dictionaries containing parsed filename details and extracted text from each PDF.
        """
        dict_details = []
        smb_folder_path = fr"\\{self.smb_server}\{share_name}\{self.rpa_path}\{self.folder_path}\{self.doc_type}"
        files = listdir(smb_folder_path, username=self.smb_username, password=self.smb_password)

        for filename in files:
            if filename.endswith(".pdf"):
                parsed_data = self.parse_filename(filename)
                if parsed_data:
                    smb_file_path = os.path.join(self.rpa_path, self.folder_path, self.doc_type, filename)
                    with open_file(fr"\\{self.smb_server}\{share_name}\{smb_file_path}", username=self.smb_username,
                                   password=self.smb_password, mode='rb') as fd:
                        file_contents = fd.read()
                    text = self.extract_text_from_pdf(file_contents)
                    parsed_data['text'] = text
                    dict_details.append(parsed_data)

        return dict_details

    def search_in_blocks(self, texts, names, dict_details):
        """
        Searches for each name in predefined blocks of text within each provided text,
        accounting for potential irregular spacing and partial words.

        Args:
            texts (list): A list of texts, each corresponding to a PDF.
            names (list): A list of names to search for, corresponding to the texts.
            dict_details (list): A list of dictionaries with details about each PDF.

        Returns:
            dict: A dictionary with each name and the blocks where it was found.
        """
        results = {}

        for i, text in enumerate(texts):
            name = names[i]
            vkn = dict_details[i]['vkn']
            date = dict_details[i]['date']

            # Define the block pattern
            block_pattern = r'(T\.C[\.,]\s+[^\s]+\s+TİCARET\s+SİCİLİ[\s\S]+?)(?=T\.C[\.,]\s+[^\s]+\s+TİCARET\s+SİCİLİ|$)'

            matches = re.findall(block_pattern, text)

            # Prepare the regex pattern for the name, allowing for irregular spacing
            modified_name = r'\s*'.join(re.escape(part) for part in name.split())
            keyword_regex = re.compile(modified_name, re.IGNORECASE | re.DOTALL)

            # Search for the name in the blocks
            filtered_matches = [match for match in matches if keyword_regex.search(match)]
            found_by = "name"

            if not filtered_matches:
                self.logger.info(f"Name '{name}' not found in blocks, searching for VKN: {vkn}")
                # Search by VKN
                vkn_regex = re.compile(r'\b' + re.escape(vkn) + r'\b')
                filtered_matches = [match for match in matches if vkn_regex.search(match)]
                found_by = "vkn"

            if not filtered_matches:
                # Embedded VKN
                vkn_embedded_regex = re.compile(r'\d*' + re.escape(vkn) + r'\d*')
                filtered_matches = [match for match in matches if vkn_embedded_regex.search(match)]
                found_by = "embedded vkn"

            if filtered_matches:
                self.logger.info(f"Found {len(filtered_matches)} blocks for '{name}' using {found_by}")
                entry = {
                    'date': date,
                    'blocks': filtered_matches,
                    'found_by': found_by
                }
                # Accumulate blocks under name
                if name not in results:
                    results[name] = [entry]
                else:
                    results[name].append(entry)

        return results

    def process_documents(self, share_name):
        """
        Processes documents by extracting texts from PDFs and searching for specific names in blocks.

        Args:
            share_name (str): The name of the share on the SMB server.

        Returns:
            dict: A dictionary with the names and the blocks where they were found.
        """
        # Step 1: Get the latest folder dynamically
        self.folder_path = self.specific_date if self.specific_date else self.get_latest_folder(share_name)

        # Step 2: Extract texts from PDFs
        dict_details = self.extract_texts_from_pdfs_on_smb(share_name)
        df_details = pd.DataFrame(dict_details)
        df_details = df_details[['name', 'vkn']]
        df_details = df_details.drop_duplicates(subset=["name"], keep='first')

        # Step 3: Collect all text in a single string
        names = [item['name'] for item in dict_details]
        # text = '\n'.join(entry['text'] for entry in dict_details)
        texts = [entry['text'] for entry in dict_details]
        # Step 4: Search for names in the text blocks
        blocks = self.search_in_blocks(texts, names, dict_details)
        return df_details, blocks, self.folder_path, texts
