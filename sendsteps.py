#!/usr/bin/env python3
"""
Script to retrieve step data from Garmin Connect.
Run this periodically to update your daily step count.
"""

from garminconnect import Garmin
from datetime import date, timedelta
from dotenv import load_dotenv
import requests
import os
import json
import sys

from garth.exc import GarthException, GarthHTTPError

from garminconnect import (
    Garmin,
    GarminConnectAuthenticationError,
    GarminConnectConnectionError,
    GarminConnectTooManyRequestsError,
)

# Load environment variables from .env file
load_dotenv()

def sendToTracker(stepdata):
    token = os.environ.get("TRACKER_TOKEN")

    jsondata = json.dumps(stepdata)
    headers = {
        'Content-Type': 'application/json'
    }

    print("Sending the following information:")
    print(jsondata)

    response = requests.put(f"https://steps.wlling.net/api/steps?token={token}", data=jsondata, headers=headers)
    print("Response:")
    print(response.text)

def sendRetroactiveSteps(days_back):
    """
    Retrieve and send step data for a specified number of days in the past.

    Args:
        days_back: Number of days in the past to retrieve step data for
    """
    # Initialize Garmin client
    tokenstore = os.getenv("GARMINTOKENS")

    print("Attempting to use saved authentication tokens...")
    client = Garmin()
    client.login(tokenstore)

    # Get step data for each day (starting from today)
    for day_offset in range(days_back):
        target_date = date.today() - timedelta(days=day_offset)
        date_str = target_date.strftime('%Y-%m-%d')

        try:
            print(f"\nRetrieving step data for {date_str}...")
            stats = client.get_stats(date_str)
            total_steps = stats["totalSteps"]

            print(f"  Total Steps: {total_steps}")

            stepdata = {
                'date': date_str,
                'steps': total_steps,
            }

            sendToTracker(stepdata)

        except Exception as e:
            print(f"Error retrieving data for {date_str}: {e}")
            continue

if __name__ == '__main__':
    try:
        # Check if a number of days argument was provided
        if len(sys.argv) > 1:
            days = int(sys.argv[1])
            print(f"Sending step data for the last {days} day(s)...")
            sendRetroactiveSteps(days)
        else:
            # Default behavior: send today's steps only
            sendRetroactiveSteps(1)

    except ValueError:
        print("Error: Please provide a valid number of days")
        exit(1)
    except Exception as e:
        print(f"Error: {e}")
        exit(1)
