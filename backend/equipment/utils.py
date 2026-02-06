import pandas as pd

def analyze_csv(file):
    """
    Reads CSV file and returns data as list of dicts and summary statistics
    """
    try:
        df = pd.read_csv(file)
    except Exception as e:
        raise ValueError(f"Invalid CSV file: {str(e)}")

    # Data as list of dicts (for table display)
    data = df.to_dict(orient='records')

    # Analytics summary
    summary = {
        "total_equipment": len(df),
        "avg_flowrate": df['Flowrate'].mean() if 'Flowrate' in df else None,
        "avg_pressure": df['Pressure'].mean() if 'Pressure' in df else None,
        "avg_temperature": df['Temperature'].mean() if 'Temperature' in df else None,
        "equipment_type_distribution": df['Type'].value_counts().to_dict() if 'Type' in df else {}
    }

    return data, summary
