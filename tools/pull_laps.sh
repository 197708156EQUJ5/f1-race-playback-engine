#!/bin/bash

# 1. Check if both arguments are provided
if [ -z "$1" ] || [ -z "$2" ]; then
    echo "Usage: $0 <year> <round>"
    echo "Example: $0 2010 1"
    exit 1
fi

YEAR=$1
ROUND=$2

echo "Initializing data fetch for Year: $YEAR, Round: $ROUND..."

# 2. Dynamically fetch the total laps for this specific year and round
TOTAL_LAPS=$(wget -qO- "https://api.jolpi.ca/ergast/f1/${YEAR}/${ROUND}/laps/" | jq -r '.MRData.total')

# 3. Handle errors if the API is down or arguments are invalid
if [ -z "$TOTAL_LAPS" ] || [ "$TOTAL_LAPS" == "null" ]; then
    echo "Error: Could not retrieve total laps. Please check your year and round arguments."
    exit 1
fi

echo "Total laps found: $TOTAL_LAPS. Beginning download loop..."

# 4. Loop dynamically up to the actual total lap count
for ((offset=0; offset<TOTAL_LAPS; offset+=100))
do
    filename="laps_${YEAR}_${ROUND}_${offset}.json"
    echo "Downloading offset $offset -> $filename"
    
    # 5. Fetch and save the file
    wget -qO "$filename" "https://api.jolpi.ca/ergast/f1/${YEAR}/${ROUND}/laps/?limit=100&offset=$offset"
    
    # Optional safety pause to avoid hitting rate limits
    sleep 0.5
done

echo "Finished downloading all data batches successfully!"
