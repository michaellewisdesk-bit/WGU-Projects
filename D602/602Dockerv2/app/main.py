#!/usr/bin/env python
# coding: utf-8

# Import statements

# In[2]:


# import statements
from fastapi import FastAPI, HTTPException, Query
import json
import numpy as np
import pickle
import datetime
import sys
import sklearn
import warnings
from sklearn.preprocessing import PolynomialFeatures
from pydantic import BaseModel
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)


# Opening arrival airport list

# In[3]:


def create_airport_encoding(airport: str, airports: dict) -> np.array:
    """
    create_airport_encoding is a function that creates an array the length of all arrival airports from the chosen
    departure aiport.  The array consists of all zeros except for the specified arrival airport, which is a 1. Required
    as part of input to saved polynomial regression model.

    Parameters
    ----------
    airport : str
        The specified arrival airport code as a string.

    airports: dict
        A dictionary containing all of the arrival airport codes served from the chosen departure airport.

    Returns
    -------
    np.array
        A NumPy array the length of the number of arrival airports.  All zeros except for a single 1 
        denoting the arrival airport.  Returns None if arrival airport is not found in the input list.

    """
    temp = np.zeros(len(airports))
    if airport in airports:
        temp[airports.get(airport)] = 1
        temp = temp.T
        return temp
    else:
        return None


# In[4]:


# TODO:  write the back-end logic to provide a prediction given the inputs
# requires finalized_model.pkl to be loaded ^
# the model must be passed a NumPy array consisting of the following:
# (polynomial order, encoded airport array, departure time as seconds since midnight, arrival time as seconds since midnight)
# the polynomial order is 1 unless you changed it during model training in Task 2
# YOUR CODE GOES HERE
try:
    with open("airport_encodings.json", "r") as f:
        airports = json.load(f)
except FileNotFoundError:
    print("airport_encodings.json not found. Download file and move to appropriate folder.")
    sys.exit(1)

try:
    with open("finalized_model.pk1", "rb") as f:
        model = pickle.load(f)
except FileNotFoundError:
    print("finalized_model.pk1 not found. Run previous pipeline scripts.")
    sys.exit(1)
#poly_tf_v2.pk1
try:
    with open("poly_tf_v2.pk1", "rb") as f:
        poly = pickle.load(f)
except FileNotFoundError:
    poly = None


# In[5]:


def sec_to_midnight(time_str: str) -> int:
    try:
        hours, minutes = map(int, time_str.split(":"))
        if not (0 <= hours <= 23 and 0 <= minutes <= 59):
            raise ValueError("Invalid Time")
        return hours * 3600 + minutes * 60
    except (ValueError, AttributeError):
        raise ValueError("Invalid time format.")


# In[6]:


def prediction(dep_airport: str, arr_airport: str, dep_time: str, arr_time: str) -> float:
    dep_sec = sec_to_midnight(dep_time)
    arr_sec = sec_to_midnight(arr_time)

    airport_enc = create_airport_encoding(arr_airport, airports)
    if airport_enc is None:
        raise ValueError(f"Couldnt encode arrival airport '{arr_airport}'")

    polynomial_order = 1

    feat = np.concatenate([[polynomial_order], airport_enc, [dep_sec, arr_sec]]).reshape(1, -1)
    if poly is not None:
        feat_poly = poly.transform(feat)
    else:
        raise ValueError("poly_tf_v2.pk1 required for accurate prediction.")
    try:
        delay_predict = model.predict(feat_poly)[0]
        return float(delay_predict)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


# In[7]:


# TODO:  write the API endpoints.  
# YOUR CODE GOES HERE
app = FastAPI()
@app.get("/")
async def root():
    return {
        "message": "Delay Prediction is fuctional",
        "status": "operational",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "predict": "/predict/delay"
        },
        "open_airports": list(airports.keys())[:10] if airports else []
    }

@app.get("/predict/delay")
async def predict_delay(
    dep_airport: str = Query(..., description="IATA departure airport code (e.g., LAX)"),
    arr_airport: str = Query(..., description="IATA arrival airport code (e.g., DFW)"),
    dep_time: str = Query(..., description="Local departure time in HH:MM format (e.g., 15:30)"),
    arr_time: str = Query(..., description="Local arrival time in HH:MM format (e.g., 15:30)")
):
    try:
        if not dep_airport or not arr_airport or not dep_time or not arr_time:
            return HTTPException(status_code = 400, detail = "Missing Perameter")
            
        delay_predict = prediction(
             dep_airport, arr_airport, dep_time, arr_time
        )
        return {
            "dep_airport": dep_airport,
            "arr_airport": arr_airport,
            "dep_time": dep_time,
            "arr_time": arr_time,
            "avg_delay": delay_predict,
            "units": "minutes",
            "timestamp": datetime.datetime.now().isoformat()
         }
    except ValueError as e:
            raise HTTPException(status_code = 400, detail = str(e))
    except Exception as e:
            raise HTTPException(status_code = 500, detail = str(e))

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.datetime.now().isoformat(),
        "model_loaded": model is not None,
        "airports_loaded": len(airports) if airports else 0
    }


# In[ ]:




