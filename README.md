# VisionAI — AI-Powered Business Management System



**VisionAI** is a Python-based business management application designed to help small businesses manage inventory, record sales, monitor financial performance, and interact with business data through an AI assistant.



It combines Streamlit, SQLite, and Google's Gemini API to provide business management tools with role-based access and multilingual AI assistance.



## Features



### Business Management

- Business-specific workspaces.

- User authentication and session management.

- Role-based access for owners, managers, and employees.



### Inventory Management

- Add and manage products.

- Track product quantities and prices.

- Restock existing products.

- Prevent duplicate product entries.



### Sales Management

- Record sales.

- Automatically update inventory after sales.

- Maintain business-specific sales records.



### Business Analytics

- Monitor revenue and gross profit.

- Track total sales.

- Calculate average transaction value.

- Identify best-selling and least-selling products.

- Analyze revenue over time.

- Restrict financial metrics to authorized roles.



### AI Business Assistant

- Ask questions about business data using natural language.

- Retrieve inventory and sales information.

- Analyze business performance.

- Support English, Amharic, Afaan Oromoo, and Tigrinya.



## Technology Stack



- Python 3.12

- Streamlit

- SQLite

- Google Gemini API

- Pandas

- Pillow

- Streamlit Cookies Controller



## Project Structure



```text

vision_ai_copilot/

â”œâ”€â”€ app.py

â”œâ”€â”€ requirements.txt

â”œâ”€â”€ README.md

â”œâ”€â”€ .gitignore

â””â”€â”€ src/

&#x20;   â”œâ”€â”€ ai_engine.py

&#x20;   â””â”€â”€ database.py

```



## Installation (Windows)



### 1. Clone the repository



```bash

git clone https://github.com/muntayeasres-commits/vision-ai.git

cd vision-ai

```



### 2. Create a virtual environment



```bash

python -m venv .venv

```



### 3. Activate the environment



```bash

.venv\\Scripts\\activate

```



### 4. Install dependencies



```bash

python -m pip install -r requirements.txt

```



## Configure Google Gemini API



Create a folder named `.streamlit` inside the project directory, then create a file named `secrets.toml` inside it.



Add your Gemini API key:



```toml

GEMINI_API_KEY = "your_gemini_api_key_here"

```



Never publish your actual API key or commit `secrets.toml` to GitHub.



## Run the Application



With your virtual environment activated, start Streamlit:



```bash

streamlit run app.py

```



## Author



**Asres Muntaye**



Python Developer | AI Student



GitHub: https://github.com/muntayeasres-commits
