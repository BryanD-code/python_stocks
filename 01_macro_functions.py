from eod import EodHistoricalData
import datetime as dt
import json
import pandas as pd
import requests
import os 
from dotenv import load_dotenv
import numpy as np
import matplotlib.pyplot as plt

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


def get_precios_cierre(folder='files',adj_close=False):
    """
    devuelve archivo con los precios de cierre
    puedo elegir el tipo de cierre a devolver
    """
    files = [file for file in os.listdir(folder) if not file.startswith('0')]

    closes = pd.DataFrame()
    for file in files:
        if adj_close:
            df = pd.DataFrame(pd.read_csv(f"{folder}/{file}",
                                          index_col='date')['adjusted_close'])
            df = df.rename(columns={'adjusted_close':file[:-4]})
        else:
            df = pd.DataFrame(pd.read_csv(f"{folder}/{file}",
                                                      index_col='date')['close'])
            df = df.rename(columns={'close':file[:-4]})

            if closes.empty:
                closes = df
            else:
                closes = pd.concat([closes, df], axis = 1)
    closes.to_csv(f"{folder}/0-closes.csv")
    return closes


def get_rendimiento_cierres(folder, filename):
    """
    Devuelve los rendiminetos de los cierres
    """
    try:
        data = pd.read_csv(f"{folder}/{filename}", index_col=['date'])

    except Exception as e:
            print(f"Hay un problema{e}")
    return np.log(data).diff().dropna()

def get_corr(data):
    """
    Obtener las correlaciones de los cierres
    """
    return data.corr()

def plot_cierres(closes, relative=False):
    """
    plot cierres, relativos o absulutos de las securities
    """
    if closes.endswith('.csv'):
        closes = pd.read_csv(closes, index_col=['date'])
    else:
        closes = pd.read_excel(closes, index_col=['date'])
    if relative:
        relative_change = closes / closes.iloc[0] - 1
        relative_change.plot()
        plt.axhline(0, c='r',ls='--')
        plt.grid(axis='y')
        plt.show()
    else:
        closes.plot()
        plt.grid(axis='y')
        plt.show()

def main():
    load_dotenv()
    key = os.getenv('API_KEY_EODHD')
    if not key:
        raise ValueError("No se econtro la API-KEY")
    # Ahora llamo a la funcion con la key
    #print(obtener_tipo(get_exchange_data(key)))
    nq = get_nq()
    #get_data(*nq, key=key, path='all_nq')
    #get_data("AAPL","MSFT","NVDA", key=key, path='3_best')
    #get_precios_cierre(folder='3_best')
    #print(get_rendimiento_cierres("all_nq","0-closes.csv"))
    #print(get_corr(get_rendimiento_cierres("all_nq","0-closes.csv")))
    plot_cierres('3_best/0-closes.csv',relative=True)
if __name__ == '__main__':
    main()
