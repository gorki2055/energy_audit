import pandas as pd
import tkinter as tk
from tkinter import filedialog
import os

def get_file_path():
    """
    Opens a graphical file dialog to select an Excel or CSV file.
    """
    root = tk.Tk()
    root.withdraw() 
    root.attributes('-topmost', True)

    file_path = filedialog.askopenfilename(
        title="Select Cumulative Meter Data File",
        filetypes=[
            ("Data Files", "*.xlsx *.xls *.csv"), 
            ("Excel Files", "*.xlsx *.xls"),
            ("CSV Files", "*.csv"),
            ("All Files", "*.*")
        ]
    )
    
    return file_path

def calculate_cumulative_daily_energy():
    """
    Reads cumulative meter data and calculates daily consumption 
    by finding the difference between the daily max and min readings.
    """
    print("Waiting for file selection...")
    file_path = get_file_path()

    if not file_path:
        print("Operation cancelled. No file was selected.")
        return

    try:
        print(f"Loading data from: {file_path}")
        
        # 1. Determine file extension and read file
        file_name, file_extension = os.path.splitext(file_path)
        
        if file_extension.lower() == '.csv':
            df = pd.read_csv(file_path)
        elif file_extension.lower() in ['.xlsx', '.xls']:
            df = pd.read_excel(file_path)
        else:
            print(f"Error: Unsupported file format '{file_extension}'.")
            return

        # 2. Define our target columns based on your new format
        time_col = 'Data Time'
        energy_col = 'Active Energy Import (+A)(kWh)'

        # 3. Clean and prep the data
        # Ensure energy column is numeric and time column is datetime
        df[energy_col] = pd.to_numeric(df[energy_col], errors='coerce').fillna(0)
        df[time_col] = pd.to_datetime(df[time_col])

        # 4. Extract the Date into a new column
        df['Date'] = df[time_col].dt.date

        # 5. Group by 'Date' and calculate the difference (Max - Min)
        # Because the meter is cumulative, daily usage is the highest reading minus the lowest reading that day.
        daily_consumption = df.groupby('Date')[energy_col].agg(
            lambda x: x.max() - x.min()
        ).reset_index()

        # 6. Rename columns for output
        daily_consumption.columns = ['Date', 'Daily Energy Consumption (kWh)']

        # Print the results
        print("\n--- Daily Energy Consumption (From Meter Readings) ---")
        print(daily_consumption.to_string(index=False))
        
        # 7. Save the result matching the input file format
        input_dir = os.path.dirname(file_path)
        
        if file_extension.lower() == '.csv':
            output_filename = os.path.join(input_dir, "daily_meter_summary.csv")
            daily_consumption.to_csv(output_filename, index=False)
        else:
            output_filename = os.path.join(input_dir, "daily_meter_summary.xlsx")
            daily_consumption.to_excel(output_filename, index=False)
            
        print(f"\nSummary successfully saved to: {output_filename}")

    except KeyError as e:
        print(f"Error: Could not find the expected column {e}. Please ensure your file headers match exactly.")
    except Exception as e:
        print(f"An error occurred while processing the file: {e}")

# --- Run the program ---
if __name__ == "__main__":
    calculate_cumulative_daily_energy()