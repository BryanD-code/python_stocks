import json
import pandas as pd
import requests
import os 
from dotenv import load_dotenv

def get_exchange_data(key, exchange='NYSE'):
    '''
    devuelve metadata para un exchange especifico
    disponibles: US, NASDAQ, etc..

    '''
    #endpoint = f"https://eodhd.com/api/eod/"
    endpoint = f"https://eodhistoricaldata.com/api/exchange-symbol-list/"
    endpoint += f"{exchange}?api_token={key}&fmt=json"
    print("Descargando datos")
    call = requests.get(endpoint).text
    exchange_data = pd.DataFrame(json.loads(call))
    print("descarga compleda")
    return exchange_data

def main():
    load_dotenv()
    key = os.getenv('API_KEY_EODHD')
    if not key:
        raise ValueError("No se econtro la API-KEY")
    # Ahora llamo a la funcion con la key
    print(get_exchange_data(key))
if __name__ == '__main__':
    main()
