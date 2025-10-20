# Ticari Sicil Gazetesi Project

This project is designed to process and analyze changes published in the Ticari Sicil Gazetesi (Commercial Registry Gazette). The scripts included in this project handle different types of changes such as address, authority, capital, and others, extracting relevant information and potentially performing further actions like commentary or analysis.

There are two types: Satıcı and Tüketici. The project runs differently for two types.

PDF's are downloaded from Ticaret Sicil Gazetesi with RPA and saved to rpa_path = r"Ortak\\IT&Risk\\TSG\\". Under date, there are different folders for Tüketici and Satıcı. 

PDF's are read from the directory. Text is got with OCR. 

Relevant text is sent to GPT Api. The returning text is then converted to tabular format.

* * *

Requirements
------------

This project relies on the following libraries and their specific versions:

### Python Libraries

- annotated-types==0.7.0
- anyio==4.4.0
- appnope==0.1.4
- argon2-cffi==23.1.0
- argon2-cffi-bindings==21.2.0
- arrow==1.3.0
- asttokens==2.4.1
- async-lru==2.0.4
- attrs==24.2.0
- babel==2.16.0
- beautifulsoup4==4.12.3
- bleach==6.1.0
- certifi==2024.7.4
- cffi==1.17.1
- charset-normalizer==3.3.2
- click==8.1.7
- comm==0.2.2
- cryptography==43.0.1
- debugpy==1.8.5
- decorator==5.1.1
- defusedxml==0.7.1
- distro==1.9.0
- exceptiongroup==1.2.2
- executing==2.1.0
- fastapi==0.114.1
- fastjsonschema==2.20.0
- fqdn==1.5.1
- h11==0.14.0
- httpcore==1.0.5
- httpx==0.27.0
- idna==3.7
- importlib_metadata==8.5.0
- ipykernel==6.29.5
- ipython==8.18.1
- ipywidgets==8.1.5
- isoduration==20.11.0
- jedi==0.19.1
- Jinja2==3.1.4
- json5==0.9.25
- jsonpointer==3.0.0
- jsonschema==4.23.0
- jsonschema-specifications==2023.12.1
- jupyter==1.1.1
- jupyter-console==6.6.3
- jupyter-events==0.10.0
- jupyter-lsp==2.2.5
- jupyter_client==8.6.2
- jupyter_core==5.7.2
- jupyter_server==2.14.2
- jupyter_server_terminals==0.5.3
- jupyterlab==4.2.5
- jupyterlab_pygments==0.3.0
- jupyterlab_server==2.27.3
- jupyterlab_widgets==3.0.13
- MarkupSafe==2.1.5
- matplotlib-inline==0.1.7
- mistune==3.0.2
- nbclient==0.10.0
- nbconvert==7.16.4
- nbformat==5.10.4
- nest-asyncio==1.6.0
- notebook==7.2.2
- notebook_shim==0.2.4
- numpy==2.0.1
- openai==1.37.0
- overrides==7.7.0
- packaging==24.1
- pandas==2.2.2
- pandocfilters==1.5.1
- parso==0.8.4
- pdf2image==1.17.0
- pexpect==4.9.0
- pillow==10.4.0
- platformdirs==4.3.2
- prometheus_client==0.20.0
- prompt_toolkit==3.0.47
- psutil==6.0.0
- ptyprocess==0.7.0
- pure_eval==0.2.3
- pycparser==2.22
- pydantic==2.8.2
- pydantic_core==2.20.1
- Pygments==2.18.0
- pyspnego==0.11.1
- pytesseract==0.3.10
- python-dateutil==2.9.0.post0
- python-dotenv==1.0.1
- python-json-logger==2.0.7
- pytz==2024.1
- PyYAML==6.0.2
- pyzmq==26.2.0
- referencing==0.35.1
- requests==2.32.3
- rfc3339-validator==0.1.4
- rfc3986-validator==0.1.1
- rpds-py==0.20.0
- Send2Trash==1.8.3
- six==1.16.0
- smbprotocol==1.14.0
- sniffio==1.3.1
- soupsieve==2.6
- stack-data==0.6.3
- starlette==0.38.5
- terminado==0.18.1
- tesserocr==2.7.1
- tinycss2==1.3.0
- tomli==2.0.1
- tornado==6.4.1
- tqdm==4.66.4
- traitlets==5.14.3
- types-python-dateutil==2.9.0.20240906
- typing_extensions==4.12.2
- tzdata==2024.1
- Unidecode==1.3.8
- uri-template==1.3.0
- urllib3==2.2.3
- uvicorn==0.30.6
- wcwidth==0.2.13
- webcolors==24.8.0
- webencodings==0.5.1
- websocket-client==1.8.0
- widgetsnbextension==4.0.13
- XlsxWriter==3.2.0
- zipp==3.20.2


### Custom Libraries

*   `kf-logger-python==1.0.8`

* * *

## Table of Contents

- [Ticari Sicil Gazetesi Project](#ticari-sicil-gazetesi-project)
  - [Author](#author)
  - [Table of Contents](#table-of-contents)
  - [Project Structure](#project-structure)
  - [Installation](#installation)
  - [Usage](#usage)
  - [Scripts Overview](#scripts-overview)
    - [final\_notebook.ipynb](#final_notebookipynb)
    - [document\_processor.py](#document_processorpy)
    - [functions.py](#functionspy)
    - [gpt\_commenter.py](#gpt_commenterpy)
    - [processor\_address\_changes.py](#processor_address_changespy)
    - [processor\_authority\_changes.py](#processor_authority_changespy)
    - [processor\_capital\_changes.py](#processor_capital_changespy)
    - [processor\_other\_changes.py](#processor_other_changespy)
    - [processor\_purpose\_changes.py](#processor_purpose_changespy)
    - [processor\_share\_changes.py](#processor_share_changespy)
    - [processor\_title\_changes.py](#processor_title_changespy)
    - [specs.py](#specspy)
  - [Environment Setup](#environment-setup)
  - [Api Documentation](#api-documentation)


## Project Structure

- `src/`: Contains the core scripts for processing and analyzing the changes.
  - `input/`: Input files or data are stored here. In final version, this folder is not used. The pdf's are imported from RPA folder form shared server. 
  - `notebooks/`: Jupyter notebooks for experimenting and documenting the processing steps.
    - `archive/`: Archived versions of notebooks.
    - `final_notebook.ipynb`: the notebook to run the project.
  - `output/`: Output files generated from the scripts. Excel outputs and chatgpt comments are saved here.
  - `samples/`: Sample files used for testing or as examples.
  - `.env`: Environment variables file for configuring sensitive information like database credentials and gpt api.
  - `document_processor.py`: Processes PDF documents extracted from the Ticari Sicil Gazetesi. Returns text files in a dict matched with names.
  - `functions.py`: Utility functions used across the project.
  - `gpt_commenter.py`: Script to generate comments using GPT on the extracted data.
  - `processor_address_changes.py`: Processes address change records.
  - `processor_authority_changes.py`: Processes authority change records.
  - `processor_capital_changes.py`: Processes capital change records.
  - `processor_other_changes.py`: Processes other types of changes.
  - `processor_purpose_changes.py`: Processes purpose change records.
  - `processor_share_changes.py`: Processes share change records.
  - `processor_title_changes.py`: Processes title change records.
  - `specs.py`: Configuration and specification details for processing.
- `tsg/`: Contains other related files and resources.
- `.gitignore`: Specifies files and directories to ignore in version control.
- `README.md`: This file.
- `requirements.txt`: Python dependencies for the project.
- `tsg.key`: Key file for accessing a specific resource or service.

## Installation

1. Clone this repository:

    ```bash
    git clone ssh://git@bitbucket.internal:8001/idea/tsg-service.git
    ```

2. Navigate to the project directory:

    ```bash
    cd ticari_sicil_gazetesi
    ```

3. Create and activate a virtual environment:

    ```bash
    python3 -m venv venv
    source venv/bin/activate  # On Windows use `venv\Scripts\activate`
    ```

4. Install the required packages:

    ```bash
    pip install -r requirements.txt
    ```

5. Set up the environment variables by copying `.env.example` to `.env` and updating the necessary fields:

    ```bash
    cp .env.example .env
    ```

## Usage

After setting up the environment, you can run [notebooks/final_notebook.ipynb](#final_notebookipynb) to process the Ticari Sicil Gazetesi data.

## Scripts Overview

### final_notebook.ipynb

Running the notebook in the order calls scripts. Before running it, the type and the date shall be set.

### document_processor.py

This script is responsible for processing documents extracted from the Ticari Sicil Gazetesi. It parses the documents, extracts relevant data, and prepares it for further analysis.

### functions.py

Contains utility functions that are shared across different scripts in the project. These functions handle common tasks like cleaning output.

### gpt_commenter.py

This script uses a GPT model to generate comments or insights based on the extracted data from the Ticari Sicil Gazetesi. It can be used to automate the generation of summaries or analysis of the changes.

### processor_address_changes.py

Processes address changes published in the Ticari Sicil Gazetesi. The script extracts and processes information related to changes in the registered addresses of companies.

### processor_authority_changes.py

Handles the extraction and processing of authority changes. This script is focused on identifying and analyzing changes in the authority or management structure of companies.

### processor_capital_changes.py

This script processes changes related to the capital structure of companies, such as increases or decreases in capital.

### processor_other_changes.py

Handles other types of changes that do not fall under the specific categories like address or authority changes. This script is more general-purpose.

### processor_purpose_changes.py

Processes changes in the declared purpose or objectives of companies. It extracts and handles information related to modifications in a company's business purpose.

### processor_share_changes.py

Deals with changes in the shareholding structure of companies. This script extracts and processes data related to the transfer or reallocation of shares.

### processor_title_changes.py

This script processes title changes, handling any modifications to the official titles or designations within the companies listed in the Ticari Sicil Gazetesi.

### specs.py

Contains the configuration and specifications required for processing the Ticari Sicil Gazetesi data. This script includes settings like database connections, file paths, and other constants.

## Environment Setup

Make sure to set up the `.env` file with the necessary environment variables, including database credentials, API keys, and other configuration settings required by the scripts.

## Api Documentation
