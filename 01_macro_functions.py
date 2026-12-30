from eod import EodHistoricalData
import datetime as dt
import json
import pandas as pd
import requests
import os 
from dotenv import load_dotenv

#Un periodo de un año por defecto
DEFAULT_DATE = dt.date.today() - dt.timedelta(396)
HOY = dt.date.today()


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

def obtener_tipo(exchange_data, type='Common Stock'):
    '''
    Devuelve una lista de el tipo de valores que queramos
    Common Stock, ETF, Fund, etc..
    '''
    symbols = exchange_data[exchange_data.Type == type]
    return symbols.Code.to_list()

def get_nq(symbols = True, sector= False):
    '''
    devuelve metadatos de nasdaq 100
    se puede filtrar por sectores
    '''
    nq = pd.read_csv('datasets/nq100.csv')
    if sector:
        nq = nq[nq.Sector == sector]
    if symbols:
        return nq['Symbol']
    else:
        return nq

def get_data(*tickers, key, path='files',date=DEFAULT_DATE):
    """
    descarga y guarda como csv el price de los datos selecionados
    """
    if not os.path.exists(f"{os.getcwd()}/{path}"):
        os.mkdir(path)
    downloaded = 0
    skipped = 0
    tickers_skipped = []

    client = EodHistoricalData(key)
    for ticker in tickers:
        try:
            print(f"Descargando{ticker}")
            df = pd.DataFrame(client.get_prices_eod(ticker, from_=date))
            df.index = pd.DatetimeIndex(df.date)
            df = df.drop(columns=['date'])
            df.to_csv(f"{path}/{ticker}.csv")
            downloaded+=1
        except:
            print(f"{ticker} no encontrado,pasando...")
            skipped+=1
            tickers_skipped.append(ticker)
    print("Descarga completada")
    print(f"Dtos descargados {downloaded}")
    print(f"Datos omitidos {skipped}")
    if tickers_skipped:
        print("datos omitidos" .center(30, "="))
        for ticker in tickers_skipped:
            print(ticker)



def main():
    load_dotenv()
    key = os.getenv('API_KEY_EODHD')
    if not key:
        raise ValueError("No se econtro la API-KEY")
    # Ahora llamo a la funcion con la key
    #print(obtener_tipo(get_exchange_data(key)))
    nq = get_nq()
    #get_data(*nq, key=key, path='all_nq')
    get_data("AAPL","MSFT","NVDA", key=key, path='3_best')
if __name__ == '__main__':
    main()
