# NDU's HNG STAGE TWO TASK

This is a simple API that provides information on countries, their exchange rate, gdp, currency code, amongst other information about that country, it interacts with external api's to get upto date data on each country, and can be refreshed at will.

# Tech Stack

- Python (FastAPI) for the backend logic
- MySQL for the database

# Setup Instructions

- Clone the repository into any directory of your choice

``` bash

git clone https://github.com/Forsaken324/ndus-hng-13-two.git

```

- create a virtual environment in that directory

``` bash

python3 -m venv .venv

```

- Activate that virtual environment

```

source .venv/bin/activate

```

- Install the requirements file

``` bash

pip install requirements.txt

```

- set up environment variable, create a .env file in the root directory and add a DATABASE_URL variable with the value of your database url

- move into the app folder and run the app

``` bash
cd app && uvicorn main:app

```

- For more instructions on how to use the application visit /docs

