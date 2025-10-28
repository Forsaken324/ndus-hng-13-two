from fastapi import FastAPI, HTTPException, status
from fastapi.responses import JSONResponse, FileResponse
from deps import SessionDep
import requests
from requests import RequestException

from contextlib import asynccontextmanager
from sqlmodel import SQLModel, select, func
from db import engine
from lib.validate_fields import validate_core_fields
from lib.helpers import draw_picture

from models import *

import random
from datetime import datetime, timezone

import os


def initialize_db():
    SQLModel.metadata.create_all(engine)

@asynccontextmanager
async def lifeSpan(app: FastAPI):
    initialize_db()
    yield

app = FastAPI(
    title='Country API',
    lifespan=lifeSpan
)

@app.post('/countries/refresh')
async def refresh_countries(session: SessionDep):
    countries_url = 'https://restcountries.com/v2/all?fields=name,capital,region,population,flag,currencies'
    xchange_rate_url = 'https://open.er-api.com/v6/latest/USD'
    try:
        countries_request = requests.get(countries_url, timeout=10)
        countries_request.raise_for_status()
        countries_array = countries_request.json()
    except RequestException:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                'error': 'External data source unavailable',
                'details': f'Could not fetch data from {countries_url}'
            }
        )
    

    try:
        x_rate_req = requests.get(xchange_rate_url, timeout=10)
        x_rate_req.raise_for_status()
        x_json = x_rate_req.json()

        rates = x_json.get('rates') or x_json.get('conversion_rates') or x_json.get('conversionRates')

        if rates is None:
            raise ValueError('No rates object in exchange rate api')

    except (RequestException, ValueError):
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                'error': 'External data source unavailable',
                'details': f'Could not fetch data from {xchange_rate_url}'
            }
        )

    refresh_time = datetime.now(timezone.utc)
    try:
        with session.begin():
            for country in countries_array:
                validate_core_fields(country)
                
                currency_code = None
                exchange_rate = None
                estimated_gdp = None
                
                currencies = country.get('currencies') or []
                if not currencies:
                    currency_code = None
                    exchange_rate = None
                    estimated_gdp = 0
                else:
                    currency_code = currencies[0].get('code')
                    if currency_code:

                        rate_value = rates.get(currency_code)
                        if rate_value is None:
                            estimated_gdp = None
                            exchange_rate = None
                        else:
                            exchange_rate = float(rate_value)
                            random_mul = random.randint(1000,2000)

                            if exchange_rate == 0:
                                estimated_gdp = None
                            else:                    
                                estimated_gdp = (country['population'] * random_mul) / exchange_rate

                country_in_db = session.exec(select(Country).where(Country.name.ilike(country['name']))).first() # type: ignore
                
                if country_in_db:
                    country_in_db.capital = country.get('capital')
                    country_in_db.region = country.get('region')
                    country_in_db.population = country.get('population')
                    country_in_db.currency_code = currency_code
                    country_in_db.exchange_rate = exchange_rate
                    country_in_db.estimated_gdp = estimated_gdp
                    country_in_db.flag_url = country.get('flag')
                    country_in_db.last_refreshed_at = refresh_time

                    session.add(country_in_db)
                    
                else:
                    country = Country(
                        name=country['name'],
                        capital=country.get('capital'),
                        region=country.get('region'),
                        population=country['population'],
                        currency_code=currency_code,
                        exchange_rate=exchange_rate,
                        estimated_gdp=estimated_gdp,
                        flag_url=country.get('flag'),
                        last_refreshed_at=refresh_time
                    )

                    session.add(country)


            app_store = session.exec(select(AppStore).where(AppStore.id == 1)).one_or_none()
            if not app_store:
                app_store = AppStore(id=1, total_countries=0, last_refreshed_at=refresh_time)
            total_country_no = session.exec(select(func.count()).select_from(Country)).one()
            app_store.total_countries = int(total_country_no)
            app_store.last_refreshed_at = refresh_time
            session.add(app_store)


    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={'error': 'Internal server error'}
        )

    countries_with_gdp = session.exec(select(Country).where(Country.estimated_gdp != None)).all()
    top_five = sorted(
        (country for country in countries_with_gdp if country.estimated_gdp is not None),
        key=lambda x: x.estimated_gdp, # type: ignore
        reverse=True
    )[:5] # type: ignore

    top_five_names = [c.name for c in top_five]

    draw_picture(int(app_store.total_countries), top_five_names, refresh_time)

    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={}
    )

@app.get('/countries', response_model=list[Country])
async def get_countries(session: SessionDep, region: str | None = None, currency: str | None = None, sort: str | None = None):
    if region:
        response = session.exec(select(Country).where(Country.region == region)).all()
        return response
    if currency:
        response = session.exec(select(Country).where(Country.currency_code == currency)).all()
        return response
    if sort:
        response = session.exec(select(Country).order_by(sort)).all()
        return response

    response = session.exec(select(Country)).all()
    return response

@app.get('/countries/{name}', response_model=Country)
async def get_single_country(session: SessionDep, name: str):
    country = session.exec(select(Country).where(Country.name.ilike(name))).first() # type: ignore
    if not country:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                'error': 'Country not found'
            }
        )
    return country


@app.delete('/countries/{name}')
async def delete_country(session: SessionDep, name: str):
    country = session.exec(select(Country).where(Country.name.ilike(name))).first() # type: ignore
    if not country:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                'error': 'Country not found'
            }
        )
    session.delete(country)
    session.commit()

    return JSONResponse(
        status_code=status.HTTP_204_NO_CONTENT,
        content={}
    )


@app.get('/status')
async def retrieve_status(session: SessionDep):
    app_data = session.exec(select(AppStore).where(AppStore.id == 1)).first()
    if not app_data or not app_data.last_refreshed_at:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                'detail': 'sorry no data is available yet'
            }
        )
    
    formated_date = app_data.last_refreshed_at.isoformat().replace('+00:00', 'Z') # type: ignore
    with open('output.txt', 'w') as fp:
        fp.write(app_data.last_refreshed_at.isoformat())
    response = {
        'total_countries': app_data.total_countries,
        'last_refreshed_at': formated_date
    }

    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content=response
    )

@app.get('/countries/image/')
async def retrieve_image(session: SessionDep):
    print('here')
    dir = os.listdir('./cache')
    if not dir:
        return {'error': 'Summary image not found'}
    return FileResponse('./cache/summary.png')
    